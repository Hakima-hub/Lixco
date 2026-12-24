import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "student_tasks.db"


def get_connection():
    DATABASE_DIR.mkdir(exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create new Lixco tables and safely update the existing database."""

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                due_date TEXT DEFAULT 'Not specified',
                priority TEXT DEFAULT 'medium',
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        existing_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(tasks)"
            ).fetchall()
        }

        required_columns = {
            "description": "TEXT DEFAULT ''",
            "due_date": "TEXT DEFAULT 'Not specified'",
            "priority": "TEXT DEFAULT 'medium'",
            "status": "TEXT DEFAULT 'pending'",
            "created_at": "TEXT",
            "updated_at": "TEXT"
        }

        for column, definition in required_columns.items():
            if column not in existing_columns:
                conn.execute(
                    f"ALTER TABLE tasks ADD COLUMN {column} {definition}"
                )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS subtasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                estimated_minutes INTEGER DEFAULT 30,
                status TEXT DEFAULT 'pending',
                position INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(task_id)
                    REFERENCES tasks(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS schedule_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                event_date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                category TEXT DEFAULT 'general',
                task_id INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(task_id)
                    REFERENCES tasks(id)
                    ON DELETE SET NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                reminder_date TEXT NOT NULL,
                reminder_time TEXT DEFAULT '09:00',
                task_id INTEGER,
                is_completed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(task_id)
                    REFERENCES tasks(id)
                    ON DELETE CASCADE
            )
        """)
        reminder_columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(reminders)").fetchall()
        }

        if "reminder_date" not in reminder_columns:
            conn.execute(
                "ALTER TABLE reminders ADD COLUMN reminder_date TEXT"
            )

        if "reminder_time" not in reminder_columns:
            conn.execute(
                "ALTER TABLE reminders ADD COLUMN reminder_time TEXT"
            )

        if "description" not in reminder_columns:
            conn.execute(
                "ALTER TABLE reminders ADD COLUMN description TEXT DEFAULT ''"
            )

        conn.execute("""
            UPDATE reminders
            SET reminder_date = date(remind_at)
            WHERE reminder_date IS NULL AND remind_at IS NOT NULL
        """)

        conn.execute("""
            UPDATE reminders
            SET reminder_time = time(remind_at)
            WHERE reminder_time IS NULL AND remind_at IS NOT NULL
        """)
        
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT DEFAULT '',
                category TEXT DEFAULT 'general',
                summary TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                activity_type TEXT NOT NULL,
                description TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tasks_status
            ON tasks(status)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_subtasks_task
            ON subtasks(task_id)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_schedule_date
            ON schedule_events(event_date)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_reminders_date
            ON reminders(reminder_date) 
        """)

def create_task(title, description="", due_date=None, priority="medium"):
    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO tasks (
                title,
                description,
                due_date,
                priority,
                status,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            title,
            description or "",
            due_date or None,
            priority.lower(),
            "pending",
            now,
            now
        ))

        task_id = cursor.lastrowid

        log_activity(
           "Task Created",
           f"Created task: {title}",
           connection=conn
        )

        return task_id

def create_schedule_event(
    title,
    event_date,
    start_time,
    end_time,
    description="",
    category="general",
    task_id=None
):
    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO schedule_events (
                title,
                description,
                event_date,
                start_time,
                end_time,
                category,
                task_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            title,
            description,
            event_date,
            start_time,
            end_time,
            category,
            task_id
        ))

        log_activity(
            "Schedule created",
            f"Scheduled: {title}",
            conn
        )

        return cursor.lastrowid


def get_schedule_events(event_date=None):
    with get_connection() as conn:

        if event_date:
            rows = conn.execute("""
                SELECT * FROM schedule_events
                WHERE event_date = ?
                ORDER BY start_time
            """, (event_date,)).fetchall()

        else:
            rows = conn.execute("""
                SELECT * FROM schedule_events
                ORDER BY event_date, start_time
            """).fetchall()

        return [dict(row) for row in rows]


def delete_schedule_event(event_id):
    with get_connection() as conn:

        cursor = conn.execute("""
            DELETE FROM schedule_events
            WHERE id = ?
        """, (event_id,))

        return cursor.rowcount > 0


def check_schedule_conflict(
    event_date,
    start_time,
    end_time,
    exclude_event_id=None
):
    with get_connection() as conn:

        query = """
            SELECT * FROM schedule_events
            WHERE event_date = ?
            AND start_time < ?
            AND end_time > ?
        """

        params = [event_date, end_time, start_time]

        if exclude_event_id is not None:
            query += " AND id != ?"
            params.append(exclude_event_id)

        rows = conn.execute(query, params).fetchall()

        return [dict(row) for row in rows]

def create_reminder(
    title,
    reminder_date,
    reminder_time="09:00",
    description="",
    task_id=None
):
   

    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:

        table_info = conn.execute(
            "PRAGMA table_info(reminders)"
        ).fetchall()

        columns = {row["name"] for row in table_info}

        reminder_data = {
            "title": title,
            "reminder_date": str(reminder_date),
            "reminder_time": str(reminder_time),
            "description": description or "",
            "task_id": task_id,
            "remind_at": f"{reminder_date} {reminder_time}",
            "created_at": now,
            "is_completed": 0,
            "status": "pending"
        }

        reminder_data = {
            key: value
            for key, value in reminder_data.items()
            if key in columns
        }

        column_names = list(reminder_data.keys())
        placeholders = ", ".join(["?"] * len(column_names))
        column_sql = ", ".join(column_names)

        cursor = conn.execute(
            f"""
            INSERT INTO reminders ({column_sql})
            VALUES ({placeholders})
            """,
            tuple(reminder_data.values())
        )

        log_activity(
            "Reminder created",
            f"Created reminder: {title}",
            conn
        )

        return cursor.lastrowid

def get_reminders(include_completed=False):
    with get_connection() as conn:

        if include_completed:
            rows = conn.execute("""
                SELECT * FROM reminders
                ORDER BY reminder_date, reminder_time
            """).fetchall()

        else:
            rows = conn.execute("""
                SELECT * FROM reminders
                WHERE is_completed = 0
                ORDER BY reminder_date, reminder_time
            """).fetchall()

        return [dict(row) for row in rows]


def complete_reminder(reminder_id):
    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE reminders
            SET is_completed = 1
            WHERE id = ?
        """, (reminder_id,))

        return cursor.rowcount > 0


def delete_reminder(reminder_id):
    with get_connection() as conn:

        cursor = conn.execute("""
            DELETE FROM reminders
            WHERE id = ?
        """, (reminder_id,))

        return cursor.rowcount > 0

def create_note(
    title,
    content="",
    category="general",
    summary=""
):
    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO notes (
                title,
                content,
                category,
                summary,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            title,
            content,
            category,
            summary,
            now,
            now
        ))

        log_activity(
            "Note created",
            f"Created note: {title}",
            conn
        )

        return cursor.lastrowid

def get_notes(category=None):
    with get_connection() as conn:

        if category and category != "all":
            rows = conn.execute("""
                SELECT * FROM notes
                WHERE category = ?
                ORDER BY updated_at DESC
            """, (category,)).fetchall()

        else:
            rows = conn.execute("""
                SELECT * FROM notes
                ORDER BY updated_at DESC
            """).fetchall()

        return [dict(row) for row in rows]


def get_note_by_id(note_id):
    with get_connection() as conn:

        row = conn.execute("""
            SELECT * FROM notes
            WHERE id = ?
        """, (note_id,)).fetchone()

        return dict(row) if row else None


def update_note(
    note_id,
    title,
    content,
    category="general",
    summary=""
):
    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE notes
            SET title = ?,
                content = ?,
                category = ?,
                summary = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            title,
            content,
            category,
            summary,
            datetime.now().isoformat(timespec="seconds"),
            note_id
        ))

        return cursor.rowcount > 0


def delete_note(note_id):
    with get_connection() as conn:

        cursor = conn.execute("""
            DELETE FROM notes
            WHERE id = ?
        """, (note_id,))

        return cursor.rowcount > 0

def log_activity(activity_type, description, connection=None):

    if connection is not None:
        connection.execute("""
            INSERT INTO activity_logs (
                activity_type,
                description
            )
            VALUES (?, ?)
        """, (activity_type, description))

        return

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO activity_logs (
                activity_type,
                description
            )
            VALUES (?, ?)
        """, (activity_type, description))


def get_recent_activity(limit=10):
    with get_connection() as conn:

        rows = conn.execute("""
            SELECT * FROM activity_logs
            ORDER BY created_at DESC, id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]

def _task_row_to_dict(cursor, row):
    """Convert a SQLite row into a dictionary."""
    if row is None:
        return None

    columns = [column[0] for column in cursor.description]
    return dict(zip(columns, row))


def get_tasks():
    """Retrieve all student tasks."""
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT *
            FROM tasks
            ORDER BY
                CASE priority
                    WHEN 'high' THEN 1
                    WHEN 'medium' THEN 2
                    WHEN 'low' THEN 3
                    ELSE 4
                END,
                due_date ASC
        """)

        rows = cursor.fetchall()
        return [
            _task_row_to_dict(cursor, row)
            for row in rows
        ]


def get_task_by_id(task_id):
    """Retrieve one task using its ID."""
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        )

        row = cursor.fetchone()
        return _task_row_to_dict(cursor, row)



def get_tasks(status=None):
    """Retrieve student tasks, optionally filtered by status."""

    with get_connection() as conn:

        if status and status.lower() != "all":
            cursor = conn.execute("""
                SELECT *
                FROM tasks
                WHERE LOWER(status) = LOWER(?)
                ORDER BY due_date ASC
            """, (status,))
        else:
            cursor = conn.execute("""
                SELECT *
                FROM tasks
                ORDER BY
                    CASE priority
                        WHEN 'high' THEN 1
                        WHEN 'medium' THEN 2
                        WHEN 'low' THEN 3
                        ELSE 4
                    END,
                    due_date ASC
            """)

        rows = cursor.fetchall()

        return [
            _task_row_to_dict(cursor, row)
            for row in rows
        ]


def complete_task(task_id):
    """Mark an existing task as completed."""

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE tasks
            SET status = 'completed',
                updated_at = ?
            WHERE id = ?
        """, (
            datetime.now().isoformat(timespec="seconds"),
            task_id
        ))

        return cursor.rowcount > 0
