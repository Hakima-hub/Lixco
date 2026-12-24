
from datetime import date, datetime, timedelta
from langchain_core.tools import tool
import db


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def parse_due_date(value: str) -> str:
    """
    Convert common date expressions into YYYY-MM-DD.
    """
    if not value or value.strip().lower() in [
        "not specified", "none", "no date", "unspecified"
    ]:
        return "Not specified"

    value = value.strip().lower()

    today = date.today()

    if value == "today":
        return today.isoformat()

    if value == "tomorrow":
        return (today + timedelta(days=1)).isoformat()

    if value == "next week":
        return (today + timedelta(days=7)).isoformat()

    try:
        return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
    except ValueError:
        return value


def get_priority_order(priority: str) -> int:
    priorities = {
        "urgent": 1,
        "high": 2,
        "medium": 3,
        "low": 4
    }
    return priorities.get(str(priority).lower(), 3)


def format_tasks(tasks: list) -> str:
    if not tasks:
        return "No tasks were found."

    output = []

    for task in tasks:
        output.append(
            f"Task ID: {task.get('id')}\n"
            f"Title: {task.get('title')}\n"
            f"Description: {task.get('description', '')}\n"
            f"Due date: {task.get('due_date', 'Not specified')}\n"
            f"Priority: {task.get('priority', 'medium')}\n"
            f"Status: {task.get('status', 'pending')}\n"
        )

    return "\n--------------------\n".join(output)


# =========================================================
# TASK MANAGEMENT TOOLS
# =========================================================

@tool
def create_student_task(
    title: str,
    description: str = "",
    due_date: str = "Not specified",
    priority: str = "medium"
) -> str:
    """
    Create and save a student's academic or personal task.

    Use this when the user wants to add an assignment,
    examination, revision activity, project or other task.

    Priority must be urgent, high, medium or low.
    Date format should be YYYY-MM-DD when possible.
    """
    try:
        priority = priority.lower().strip()

        if priority not in ["urgent", "high", "medium", "low"]:
            priority = "medium"

        due_date = parse_due_date(due_date)

        task_id = db.create_task(
            title=title,
            description=description,
            due_date=due_date,
            priority=priority
        )

        return (
            f"Task created successfully.\n"
            f"Task ID: {task_id}\n"
            f"Title: {title}\n"
            f"Due date: {due_date}\n"
            f"Priority: {priority}"
        )

    except Exception as error:
        return f"Could not create task: {str(error)}"


@tool
def view_student_tasks(status: str = "all") -> str:
    """
    View the student's saved tasks.

    Status can be all, pending or completed.
    """
    try:
        tasks = db.get_tasks(status=status.lower())
        return format_tasks(tasks)

    except Exception as error:
        return f"Could not retrieve tasks: {str(error)}"


@tool
def update_student_task(
    task_id: int,
    title: str = None,
    description: str = None,
    due_date: str = None,
    priority: str = None
) -> str:
    """
    Update an existing task using its task ID.

    Only provide the fields that the user wants to change.
    """
    try:
        if due_date is not None:
            due_date = parse_due_date(due_date)

        if priority is not None:
            priority = priority.lower().strip()

            if priority not in ["urgent", "high", "medium", "low"]:
                return "Invalid priority. Use urgent, high, medium or low."

        success = db.update_task(
            task_id=task_id,
            title=title,
            description=description,
            due_date=due_date,
            priority=priority
        )

        if success:
            return f"Task {task_id} updated successfully."

        return f"Task {task_id} was not found or could not be updated."

    except Exception as error:
        return f"Could not update task: {str(error)}"


@tool
def complete_student_task(task_id: int) -> str:
    """
    Mark a task as completed using its task ID.
    """
    try:
        success = db.complete_task(task_id)

        if success:
            return f"Task {task_id} marked as completed."

        return f"Task {task_id} was not found."

    except Exception as error:
        return f"Could not complete task: {str(error)}"


@tool
def prioritize_student_tasks() -> str:
    """
    Organize pending tasks by priority and approaching deadlines.
    """
    try:
        tasks = db.get_tasks(status="pending")

        if not tasks:
            return "You currently have no pending tasks."

        today = date.today()

        def sort_key(task):
            due = task.get("due_date", "Not specified")

            try:
                days_left = (
                    datetime.strptime(due, "%Y-%m-%d").date() - today
                ).days
            except (ValueError, TypeError):
                days_left = 9999

            return (
                get_priority_order(task.get("priority", "medium")),
                days_left
            )

        tasks.sort(key=sort_key)

        return (
            "Your pending tasks, organized by priority and deadline:\n\n"
            + format_tasks(tasks)
        )

    except Exception as error:
        return f"Could not prioritize tasks: {str(error)}"


# =========================================================
# SUBTASK MANAGEMENT TOOLS
# =========================================================

@tool
def create_task_subtask(
    task_id: int,
    title: str,
    description: str = "",
    estimated_minutes: int = 30
) -> str:
    """
    Add a smaller step or activity under an existing task.
    """
    try:
        subtask_id = db.create_subtask(
            task_id=task_id,
            title=title,
            description=description,
            estimated_minutes=estimated_minutes
        )

        return (
            f"Subtask created successfully.\n"
            f"Subtask ID: {subtask_id}\n"
            f"Parent task ID: {task_id}\n"
            f"Title: {title}"
        )

    except Exception as error:
        return f"Could not create subtask: {str(error)}"


@tool
def view_task_subtasks(task_id: int) -> str:
    """
    View all subtasks belonging to a particular task.
    """
    try:
        subtasks = db.get_subtasks(task_id)

        if not subtasks:
            return f"No subtasks found for task {task_id}."

        output = []

        for item in subtasks:
            output.append(
                f"Subtask ID: {item.get('id')}\n"
                f"Title: {item.get('title')}\n"
                f"Status: {item.get('status')}\n"
                f"Estimated minutes: {item.get('estimated_minutes')}"
            )

        return "\n--------------------\n".join(output)

    except Exception as error:
        return f"Could not retrieve subtasks: {str(error)}"


@tool
def complete_task_subtask(subtask_id: int) -> str:
    """
    Mark a subtask as completed using its subtask ID.
    """
    try:
        success = db.update_subtask_status(
            subtask_id,
            "completed"
        )

        if success:
            return f"Subtask {subtask_id} completed successfully."

        return f"Subtask {subtask_id} was not found."

    except Exception as error:
        return f"Could not complete subtask: {str(error)}"


# =========================================================
# SCHEDULE PLANNER TOOLS
# =========================================================

@tool
def add_schedule_event(
    title: str,
    event_date: str,
    start_time: str,
    end_time: str,
    description: str = "",
    category: str = "study",
    task_id: int = None
) -> str:
    """
    Add an event to the student's daily schedule.

    Date format: YYYY-MM-DD.
    Time format: HH:MM using the 24-hour clock.

    Check for scheduling conflicts before creating the event.
    """
    try:
        event_date = parse_due_date(event_date)

        if event_date == "Not specified":
            return "Please provide a valid event date."

        conflicts = db.check_schedule_conflict(
            event_date,
            start_time,
            end_time
        )

        if conflicts:
            return (
                "This event conflicts with an existing schedule entry. "
                "Please choose another time."
            )

        event_id = db.create_schedule_event(
            title=title,
            event_date=event_date,
            start_time=start_time,
            end_time=end_time,
            description=description,
            category=category,
            task_id=task_id
        )

        return (
            f"Schedule event added successfully.\n"
            f"Event ID: {event_id}\n"
            f"Title: {title}\n"
            f"Date: {event_date}\n"
            f"Time: {start_time} - {end_time}"
        )

    except Exception as error:
        return f"Could not add schedule event: {str(error)}"


@tool
def view_student_schedule(event_date: str = "today") -> str:
    """
    View schedule events for a particular date.

    Use today for the current day or provide YYYY-MM-DD.
    """
    try:
        if event_date.lower() == "all":
            selected_date = None
        else:
            selected_date = parse_due_date(event_date)

        events = db.get_schedule_events(selected_date)

        if not events:
            return "No schedule events found for that date."

        output = []

        for event in events:
            output.append(
                f"Event ID: {event.get('id')}\n"
                f"Title: {event.get('title')}\n"
                f"Date: {event.get('event_date')}\n"
                f"Time: {event.get('start_time')} - {event.get('end_time')}\n"
                f"Category: {event.get('category')}"
            )

        return "\n--------------------\n".join(output)

    except Exception as error:
        return f"Could not retrieve schedule: {str(error)}"


# =========================================================
# REMINDER TOOLS
# =========================================================

@tool
def create_student_reminder(
    title: str,
    reminder_date: str,
    reminder_time: str = "09:00",
    description: str = "",
    task_id: int = None
) -> str:
    """
    Create a reminder for an upcoming task, deadline or activity.

    Date format: YYYY-MM-DD.
    Time format: HH:MM using the 24-hour clock.
    """
    try:
        reminder_date = parse_due_date(reminder_date)

        if reminder_date == "Not specified":
            return "Please provide a valid reminder date."

        reminder_id = db.create_reminder(
            title=title,
            reminder_date=reminder_date,
            reminder_time=reminder_time,
            description=description,
            task_id=task_id
        )

        return (
            f"Reminder created successfully.\n"
            f"Reminder ID: {reminder_id}\n"
            f"Title: {title}\n"
            f"Date: {reminder_date}\n"
            f"Time: {reminder_time}"
        )

    except Exception as error:
        return f"Could not create reminder: {str(error)}"


@tool
def view_student_reminders(include_completed: bool = False) -> str:
    """
    View upcoming and saved reminders.

    Set include_completed to true to include completed reminders.
    """
    try:
        reminders = db.get_reminders(
            include_completed=include_completed
        )

        if not reminders:
            return "No reminders found."

        output = []

        for reminder in reminders:
            output.append(
                f"Reminder ID: {reminder.get('id')}\n"
                f"Title: {reminder.get('title')}\n"
                f"Date: {reminder.get('reminder_date')}\n"
                f"Time: {reminder.get('reminder_time')}\n"
                f"Status: {reminder.get('status')}"
            )

        return "\n--------------------\n".join(output)

    except Exception as error:
        return f"Could not retrieve reminders: {str(error)}"


@tool
def complete_student_reminder(reminder_id: int) -> str:
    """
    Mark a reminder as completed.
    """
    try:
        success = db.complete_reminder(reminder_id)

        if success:
            return f"Reminder {reminder_id} completed."

        return f"Reminder {reminder_id} was not found."

    except Exception as error:
        return f"Could not complete reminder: {str(error)}"


# =========================================================
# NOTES AND INFORMATION TOOLS
# =========================================================

@tool
def save_student_note(
    title: str,
    content: str,
    category: str = "general",
    summary: str = ""
) -> str:
    """
    Save information, lecture notes, research notes or study material.
    """
    try:
        note_id = db.create_note(
            title=title,
            content=content,
            category=category,
            summary=summary
        )

        return (
            f"Note saved successfully.\n"
            f"Note ID: {note_id}\n"
            f"Title: {title}\n"
            f"Category: {category}"
        )

    except Exception as error:
        return f"Could not save note: {str(error)}"


@tool
def view_student_notes(category: str = None) -> str:
    """
    View saved notes. Optionally filter by category.
    """
    try:
        notes = db.get_notes(category=category)

        if not notes:
            return "No saved notes found."

        output = []

        for note in notes:
            output.append(
                f"Note ID: {note.get('id')}\n"
                f"Title: {note.get('title')}\n"
                f"Category: {note.get('category')}\n"
                f"Summary: {note.get('summary', '')}\n"
                f"Content: {note.get('content', '')}"
            )

        return "\n--------------------\n".join(output)

    except Exception as error:
        return f"Could not retrieve notes: {str(error)}"


# =========================================================
# STUDY PLANNING TOOL
# =========================================================

@tool
def generate_study_plan(days: int = 7) -> str:
    """
    Generate a study plan using pending tasks and their deadlines.

    The plan is a suggestion and does not automatically add
    events to the student's calendar.
    """
    try:
        tasks = db.get_tasks(status="pending")

        if not tasks:
            return "You have no pending tasks to plan around."

        today = date.today()
        end_date = today + timedelta(days=days)

        tasks.sort(
            key=lambda task: (
                get_priority_order(task.get("priority", "medium")),
                task.get("due_date", "9999-12-31")
            )
        )

        output = [
            f"STUDY PLAN: {today.isoformat()} to {end_date.isoformat()}",
            ""
        ]

        for task in tasks:
            due_date = task.get("due_date", "Not specified")

            output.append(
                f"Task: {task.get('title')}\n"
                f"Priority: {task.get('priority')}\n"
                f"Deadline: {due_date}\n"
                f"Suggested action: Work on this task in your next "
                f"available study session.\n"
            )

        output.append(
            "Tip: Start with urgent and high-priority tasks, "
            "then allocate time to tasks with approaching deadlines."
        )

        return "\n".join(output)

    except Exception as error:
        return f"Could not generate study plan: {str(error)}"


# =========================================================
# ALL TOOLS AVAILABLE TO LIXCO
# =========================================================

lixco_tools = [
    create_student_task,
    view_student_tasks,
    update_student_task,
    complete_student_task,
    prioritize_student_tasks,

    create_task_subtask,
    view_task_subtasks,
    complete_task_subtask,

    add_schedule_event,
    view_student_schedule,

    create_student_reminder,
    view_student_reminders,
    complete_student_reminder,

    save_student_note,
    view_student_notes,

    generate_study_plan
]
