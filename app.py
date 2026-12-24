import streamlit as st
import pandas as pd
import db
from datetime import date, datetime, timedelta
from agent import run_agent

st.set_page_config(
    page_title="Lixco | Productivity Assistant",
    layout="wide",
    initial_sidebar_state="expanded"
)

db.initialize_database()

st.markdown("""
<style>
:root {
  --bg: #0b1510;
  --surface: #122219;
  --surface-2: #182d20;
  --surface-3: #20392a;
  --green: #39a96b;
  --green-bright: #59d18a;
  --text: #f2f7f3;
  --muted: #a6b8aa;
  --border: #294334;
  --danger: #f07878;
  --warning: #e8bd62;
}
.stApp {
  background: radial-gradient(ellipse at 15% 0%, #193526 0%, var(--bg) 48%);
  color: var(--text);
}
html, body, [class*="css"], .stApp,
.stApp p, .stApp label, .stApp span,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaptionContainer"] {
  color: var(--text);
}
.block-container {
  max-width: 1460px;
  padding-top: 2rem;
  padding-bottom: 3rem;
}
[data-testid="stHeader"] { background: rgba(11,21,16,.88); }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #102219 0%, #0c1912 100%);
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
.stCaption, [data-testid="stCaptionContainer"] { color: var(--muted) !important; }
h1, h2, h3, h4 {
  color: #f5fbf6 !important;
  letter-spacing: -0.025em;
}
h1 { font-size: clamp(2.1rem, 4vw, 3rem) !important; font-weight: 800 !important; }
h2, h3 { font-weight: 720 !important; }
.stMarkdown p { line-height: 1.65; }
hr { border-color: var(--border) !important; }
[data-testid="stMetric"] {
  background: linear-gradient(145deg, #1a3022, #122219);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 20px 22px;
  box-shadow: 0 8px 24px rgba(0,0,0,.16);
}
[data-testid="stMetricLabel"] p {
  color: var(--muted) !important;
  font-size: .88rem;
  font-weight: 650;
}
[data-testid="stMetricValue"] {
  color: var(--green-bright) !important;
  font-weight: 800;
}
[data-testid="stMetricDelta"] { color: var(--muted) !important; }
.stTabs [data-baseweb="tab-list"] {
  gap: 8px;
  background: #101e16;
  border: 1px solid var(--border);
  padding: 8px;
  border-radius: 14px;
}
.stTabs [data-baseweb="tab"] {
  height: 46px;
  border-radius: 10px;
  background: transparent;
  color: #bfd0c3 !important;
  font-weight: 650;
  padding: 0 16px;
}
.stTabs [data-baseweb="tab"]:hover { background: #20392a; color: white !important; }
.stTabs [aria-selected="true"] {
  background: var(--green) !important;
  color: #07140c !important;
  box-shadow: 0 4px 14px rgba(57,169,107,.22);
}
.stTabs [aria-selected="true"] * { color: #07140c !important; }
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
  background: #1b3022;
  color: var(--text);
  border: 1px solid #355641;
  border-radius: 10px;
  min-height: 2.55rem;
  font-weight: 650;
  transition: all .18s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: var(--green-bright);
  color: white;
  background: #244331;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: var(--green);
  border-color: var(--green);
  color: #07140c;
  font-weight: 750;
}
.stButton > button[kind="primary"]:hover { background: var(--green-bright); }
[data-testid="stProgressBar"] > div {
  background: #263d2e;
  border-radius: 99px;
}
[data-testid="stProgressBar"] > div > div {
  background: linear-gradient(90deg, #2e8b57, #59d18a);
  border-radius: 99px;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
}
[data-testid="stExpander"] {
  background: rgba(18,34,25,.72);
  border: 1px solid var(--border);
  border-radius: 13px;
}
[data-testid="stExpander"] summary { color: var(--text) !important; font-weight: 650; }
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input {
  background: #0e1b13 !important;
  color: var(--text) !important;
  border: 1px solid #355641 !important;
  border-radius: 9px !important;
}
[data-baseweb="select"] > div {
  background: #0e1b13 !important;
  border-color: #355641 !important;
  color: var(--text) !important;
}
[data-testid="stRadio"] label, [data-testid="stCheckbox"] label { color: var(--text) !important; }
[data-testid="stAlert"] {
  background: #172b1e;
  border: 1px solid var(--border);
  border-radius: 12px;
}
[data-testid="stChatMessage"] {
  background: #14251a;
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 12px 16px;
}
[data-testid="stChatInput"] textarea {
  background: #0e1b13 !important;
  color: var(--text) !important;
}
[data-testid="stChatInput"] {
  border-color: #355641 !important;
}
[data-testid="stVerticalBlockBorderWrapper"] {
  background: rgba(18,34,25,.65);
  border-color: var(--border) !important;
  border-radius: 14px;
}
.stProgress > div > div { background-color: var(--green); }
a { color: var(--green-bright) !important; }
::selection { background: #2e8b57; color: white; }
@media (max-width: 800px) {
  .block-container { padding-left: 1rem; padding-right: 1rem; }
  .stTabs [data-baseweb="tab"] { padding: 0 9px; font-size: .8rem; }
}
</style>
""", unsafe_allow_html=True)

def get_tasks():
    return db.get_tasks("all")


def get_task_date(task):
    value = task.get("due_date")

    if not value:
        return None

    try:
        return date.fromisoformat(str(value)[:10])
    except (ValueError, TypeError):
        return None


def is_completed(task):
    return str(task.get("status", "")).lower() == "completed"


def is_overdue(task):
    due = get_task_date(task)

    return (
        due is not None
        and due < date.today()
        and not is_completed(task)
    )


def format_due_date(value):
    if not value or str(value).lower() == "not specified":
        return "No due date"

    try:
        return date.fromisoformat(str(value)[:10]).strftime("%d %b %Y")
    except (ValueError, TypeError):
        return "No due date"


def update_task_details(
    task_id,
    title,
    description,
    due_date,
    priority,
    status
):
    now = datetime.now().isoformat(timespec="seconds")

    with db.get_connection() as conn:

        cursor = conn.execute("""
            UPDATE tasks
            SET title = ?,
                description = ?,
                due_date = ?,
                priority = ?,
                status = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            title,
            description,
            due_date,
            priority,
            status,
            now,
            task_id
        ))

        if cursor.rowcount > 0:
            db.log_activity(
                "Task Updated",
                f"Updated task: {title}",
                connection=conn
            )

        return cursor.rowcount > 0


def get_subtasks(task_id):

    with db.get_connection() as conn:

        rows = conn.execute("""
            SELECT *
            FROM subtasks
            WHERE task_id = ?
            ORDER BY position, id
        """, (task_id,)).fetchall()

        return [dict(row) for row in rows]


def create_subtask(task_id, title, description, minutes):

    with db.get_connection() as conn:

        position = conn.execute("""
            SELECT COALESCE(MAX(position), -1) + 1
            FROM subtasks
            WHERE task_id = ?
        """, (task_id,)).fetchone()[0]

        conn.execute("""
            INSERT INTO subtasks (
                task_id,
                title,
                description,
                estimated_minutes,
                position
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            task_id,
            title,
            description,
            minutes,
            position
        ))

        db.log_activity(
            "Subtask Created",
            f"Added subtask: {title}",
            connection=conn
        )


def update_subtask_status(subtask_id, completed):

    status = "completed" if completed else "pending"

    with db.get_connection() as conn:

        conn.execute("""
            UPDATE subtasks
            SET status = ?
            WHERE id = ?
        """, (status, subtask_id))


def delete_subtask(subtask_id):

    with db.get_connection() as conn:

        conn.execute("""
            DELETE FROM subtasks
            WHERE id = ?
        """, (subtask_id,))

tasks = get_tasks()

completed_tasks = [
    task for task in tasks if is_completed(task)
]

pending_tasks = [
    task for task in tasks if not is_completed(task)
]

overdue_tasks = [
    task for task in pending_tasks if is_overdue(task)
]

total_tasks = len(tasks)

completion_rate = (
    len(completed_tasks) / total_tasks
    if total_tasks > 0
    else 0
)

with st.sidebar:

    st.markdown("#  Lixco")
    st.caption("Your personal productivity workspace")
    st.divider()

    st.markdown("### Your workspace")
    st.write(date.today().strftime("%A, %d %B %Y"))

    st.markdown("**Overall progress**")
    st.progress(completion_rate)
    st.caption(
        f"{len(completed_tasks)} of {total_tasks} tasks completed "
        f"({round(completion_rate * 100)}%)"
    )

    st.divider()
    st.markdown("**Quick focus**")
    high_priority_count = sum(
        1 for task in pending_tasks
        if str(task.get("priority", "medium")).lower() == "high"
    )
    st.write(f"{high_priority_count} high-priority task(s) need attention")
    st.caption("Use the tabs to manage tasks, plan your time and organise notes.")

st.title(" Lixco")

st.write(
    "Your academic workspace for staying organised, planning ahead and making steady progress."
)

st.divider()

dashboard_tab, assistant_tab, task_tab, planner_tab, notes_tab = st.tabs([

    " Dashboard",

    " AI Assistant",

    " Task Manager",

    " Schedule Planner",

    " Notes & Information"

])

with dashboard_tab:

    st.subheader("Your Dashboard")

    st.write(
        "Monitor your academic workload, progress and upcoming deadlines."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total tasks", total_tasks)

    col2.metric("Pending", len(pending_tasks))

    col3.metric("Completed", len(completed_tasks))

    col4.metric("Overdue", len(overdue_tasks))

    st.divider()

    progress_col, priority_col = st.columns([1.15, 1])

    with progress_col:
        st.markdown("### Your progress")
        st.write("Overall task completion")
        st.progress(completion_rate)
        st.caption(
            f"{len(completed_tasks)} completed out of {total_tasks} tasks"
        )
        remaining = max(total_tasks - len(completed_tasks), 0)
        st.metric("Tasks remaining", remaining)

    with priority_col:
        st.markdown("### Pending tasks by priority")
        priority_colours = [("High", "🔴"), ("Medium", "🟡"), ("Low", "🟢")]
        for priority, symbol in priority_colours:
            count = sum(
                1 for task in pending_tasks
                if str(task.get("priority", "medium")).lower() == priority.lower()
            )
            share = count / len(pending_tasks) if pending_tasks else 0
            st.write(f"{symbol} **{priority} priority** · {count} task(s)")
            st.progress(share)

    st.divider()

    upcoming_col, overdue_col = st.columns(2)

    with upcoming_col:

        st.markdown("### Upcoming deadlines")

        upcoming = []

        for task in pending_tasks:

            due = get_task_date(task)

            if due and due >= date.today():

                upcoming.append((due, task))

        upcoming.sort(key=lambda item: item[0])

        if upcoming:

            for due, task in upcoming[:6]:

                st.markdown(
                    f"**{task['title']}**"
                )

                st.caption(
                    f"Due: {due.strftime('%d %B %Y')} "
                    f"· {task.get('priority', 'medium').title()} priority"
                )

        else:

            st.info("No upcoming deadlines.")

    with overdue_col:

        st.markdown("### Overdue tasks")

        if overdue_tasks:

            for task in overdue_tasks[:6]:

                st.markdown(
                    f"**{task['title']}**"
                )

                st.caption(
                    f"Was due: {format_due_date(task.get('due_date'))}"
                )

        else:

            st.success("You have no overdue tasks.")

    st.divider()

    st.markdown("### Recent activity")

    activities = db.get_recent_activity(8)

    if activities:

        for activity in activities:

            st.markdown(
                f"**{activity.get('activity_type')}**"
            )

            st.write(
                activity.get("description", "")
            )

            st.caption(
                activity.get("created_at", "")
            )

    else:

        st.info("Your recent activity will appear here.")

with assistant_tab:

    st.subheader("Lixco AI Assistant")

    st.write(
        "Talk to Lixco about your assignments, deadlines, "
        "study plans and academic responsibilities."
    )

    if "chat_history" not in st.session_state:

        st.session_state.chat_history = []

    st.markdown("### Suggested prompts")

    prompt_col1, prompt_col2, prompt_col3 = st.columns(3)

    if prompt_col1.button("View my tasks"):

        st.session_state.pending_prompt = (
            "Show me all my pending tasks."
        )

    if prompt_col2.button("Prioritise my work"):

        st.session_state.pending_prompt = (
            "Review my tasks and tell me what I should prioritise."
        )

    if prompt_col3.button("Create a study plan"):

        st.session_state.pending_prompt = (
            "Help me create a study plan based on my current tasks."
        )

    st.divider()

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    prompt = st.chat_input(
        "Ask Lixco anything about your academic work..."
    )

    if "pending_prompt" in st.session_state:

        prompt = st.session_state.pop("pending_prompt")

    if prompt:

        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):

            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Lixco is thinking..."):

                try:

                    history = st.session_state.chat_history[:-1]

                    answer = run_agent(
                        prompt,
                        history=history
                    )

                    if not isinstance(answer, str):
                        answer = str(answer)

                except Exception as error:

                    answer = (
                        "I encountered a problem while processing "
                        "your request. Please try again.\n\n"
                        f"Technical details: {error}"
                    )

                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

    if st.button("Clear conversation"):

        st.session_state.chat_history = []

        st.rerun()

with task_tab:

    st.subheader("Task Manager")

    st.write(
        "Create, organise, edit and monitor your academic tasks."
    )

    with st.expander("＋ Create a new task"):

        with st.form("create_task_form"):

            title = st.text_input("Task title")

            description = st.text_area(
                "Description"
            )

            enable_due_date = st.checkbox(
                "Set a due date"
            )

            due_date = st.date_input(
                "Due date",
                value=date.today() + timedelta(days=7),
                disabled=not enable_due_date
            )

            priority = st.selectbox(
                "Priority",
                ["medium", "high", "low"]
            )

            submitted = st.form_submit_button(
                "Create task",
                type="primary"
            )

            if submitted:

                if not title.strip():

                    st.error("Please enter a task title.")

                else:

                    task_id = db.create_task(
                        title=title.strip(),
                        description=description,
                        due_date=(
                            due_date.isoformat()
                            if enable_due_date
                            else None
                        ),
                        priority=priority
                    )

                    st.success(
                        f"Task created successfully. ID: {task_id}"
                    )

                    st.rerun()

    st.divider()

    filter_col, search_col = st.columns([1, 2])

    with filter_col:

        task_filter = st.selectbox(
            "Filter tasks",
            ["all", "pending", "completed"]
        )

    with search_col:

        search = st.text_input(
            "Search tasks",
            placeholder="Search by title or description"
        )

    displayed_tasks = get_tasks()

    if task_filter != "all":

        displayed_tasks = [
            task for task in displayed_tasks
            if str(task.get("status", "")).lower() == task_filter
        ]

    if search.strip():

        search_value = search.lower()

        displayed_tasks = [
            task for task in displayed_tasks
            if search_value in str(task.get("title", "")).lower()
            or search_value in str(task.get("description", "")).lower()
        ]

    st.markdown(
        f"### Your tasks ({len(displayed_tasks)})"
    )

    if not displayed_tasks:

        st.info("No tasks found.")

    for task in displayed_tasks:

        task_id = task["id"]

        completed = is_completed(task)

        with st.expander(
            f"{task['title']} · {task.get('priority', 'medium').title()} priority"
        ):

            col1, col2, col3 = st.columns(3)

            col1.write(
                f"**Due:** {format_due_date(task.get('due_date'))}"
            )

            col2.write(
                f"**Status:** {task.get('status', 'pending').title()}"
            )

            col3.write(
                f"**Task ID:** {task_id}"
            )

            if task.get("description"):

                st.write(task["description"])

            if not completed:

                if st.button(
                    "Mark as completed",
                    key=f"complete_{task_id}"
                ):

                    db.complete_task(task_id)

                    st.success("Task completed.")

                    st.rerun()

            else:

                st.success("This task is completed.")

            st.divider()

            st.markdown("#### Edit task")

            with st.form(f"edit_task_{task_id}"):

                edit_title = st.text_input(
                    "Title",
                    value=task.get("title", "")
                )

                edit_description = st.text_area(
                    "Description",
                    value=task.get("description") or ""
                )

                existing_due = get_task_date(task)

                has_due = st.checkbox(
                    "Set due date",
                    value=existing_due is not None,
                    key=f"has_due_{task_id}"
                )

                edit_due = st.date_input(
                    "Due date",
                    value=existing_due or date.today(),
                    disabled=not has_due,
                    key=f"edit_due_{task_id}"
                )

                priority_options = ["high", "medium", "low"]

                current_priority = str(
                    task.get("priority", "medium")
                ).lower()

                edit_priority = st.selectbox(
                    "Priority",
                    priority_options,
                    index=(
                        priority_options.index(current_priority)
                        if current_priority in priority_options
                        else 1
                    )
                )

                status_options = [
                    "pending",
                    "in progress",
                    "completed"
                ]

                current_status = str(
                    task.get("status", "pending")
                ).lower()

                edit_status = st.selectbox(
                    "Status",
                    status_options,
                    index=(
                        status_options.index(current_status)
                        if current_status in status_options
                        else 0
                    )
                )

                save = st.form_submit_button(
                    "Save changes"
                )

                if save:

                    if not edit_title.strip():

                        st.error("Task title cannot be empty.")

                    else:

                        update_task_details(
                            task_id,
                            edit_title.strip(),
                            edit_description,
                            (
                                edit_due.isoformat()
                                if has_due
                                else None
                            ),
                            edit_priority,
                            edit_status
                        )

                        st.success("Task updated.")

                        st.rerun()

            st.divider()

            st.markdown("#### Subtasks")

            subtasks = get_subtasks(task_id)

            if subtasks:

                for subtask in subtasks:

                    sub_col, delete_col = st.columns([5, 1])

                    with sub_col:

                        is_sub_completed = (
                            subtask.get("status") == "completed"
                        )

                        checked = st.checkbox(
                            f"{subtask['title']} "
                            f"· {subtask.get('estimated_minutes', 30)} min",
                            value=is_sub_completed,
                            key=f"sub_{subtask['id']}"
                        )

                        if checked != is_sub_completed:

                            update_subtask_status(
                                subtask["id"],
                                checked
                            )

                            st.rerun()

                    with delete_col:

                        if st.button(
                            "Delete",
                            key=f"delete_sub_{subtask['id']}"
                        ):

                            delete_subtask(subtask["id"])

                            st.rerun()

            else:

                st.caption("No subtasks yet.")

            with st.form(f"add_subtask_{task_id}"):

                st.markdown("**Break this task into smaller steps**")

                sub_title = st.text_input(
                    "Subtask title",
                    key=f"sub_title_{task_id}"
                )

                sub_description = st.text_input(
                    "Subtask description",
                    key=f"sub_description_{task_id}"
                )

                minutes = st.number_input(
                    "Estimated minutes",
                    min_value=5,
                    max_value=600,
                    value=30,
                    step=5,
                    key=f"minutes_{task_id}"
                )

                add_submitted = st.form_submit_button(
                    "Add subtask"
                )

                if add_submitted:

                    if not sub_title.strip():

                        st.error("Enter a subtask title.")

                    else:

                        create_subtask(
                            task_id,
                            sub_title,
                            sub_description,
                            minutes
                        )

                        st.success("Subtask added.")

                        st.rerun()

with planner_tab:

    st.subheader("Schedule Planner")

    st.write(
        "Organise your classes, study sessions, assignments "
        "and personal commitments."
    )

    schedule_col, reminder_col = st.columns(2)

    with schedule_col:

        st.markdown("### Create a schedule event")

        with st.form("schedule_form"):

            event_title = st.text_input(
                "Event title"
            )

            event_description = st.text_area(
                "Description"
            )

            event_date = st.date_input(
                "Date",
                value=date.today()
            )

            start_time = st.time_input(
                "Start time",
                value=datetime.strptime("09:00", "%H:%M").time()
            )

            end_time = st.time_input(
                "End time",
                value=datetime.strptime("10:00", "%H:%M").time()
            )

            category = st.selectbox(
                "Category",
                [
                    "study",
                    "class",
                    "assignment",
                    "personal",
                    "general"
                ]
            )

            available_tasks = get_tasks()

            task_options = {
                f"#{task['id']} · {task['title']}": task["id"]
                for task in available_tasks
            }

            selected_task = st.selectbox(
                "Link to task",
                ["None"] + list(task_options.keys())
            )

            schedule_submit = st.form_submit_button(
                "Add event",
                type="primary"
            )

            if schedule_submit:

                if not event_title.strip():

                    st.error("Enter an event title.")

                elif end_time <= start_time:

                    st.error(
                        "The end time must be later than the start time."
                    )

                else:

                    conflicts = db.check_schedule_conflict(
                        event_date.isoformat(),
                        start_time.strftime("%H:%M"),
                        end_time.strftime("%H:%M")
                    )

                    if conflicts:

                        st.error(
                            "This event overlaps with another event."
                        )

                        for conflict in conflicts:

                            st.write(
                                f"{conflict['title']} "
                                f"({conflict['start_time']} - "
                                f"{conflict['end_time']})"
                            )

                    else:

                        linked_task = task_options.get(selected_task)

                        db.create_schedule_event(
                            title=event_title.strip(),
                            event_date=event_date.isoformat(),
                            start_time=start_time.strftime("%H:%M"),
                            end_time=end_time.strftime("%H:%M"),
                            description=event_description,
                            category=category,
                            task_id=linked_task
                        )

                        st.success("Event added.")

                        st.rerun()

    with reminder_col:

        st.markdown("### Create a reminder")

        with st.form("reminder_form"):

            reminder_title = st.text_input(
                "Reminder title"
            )

            reminder_description = st.text_area(
                "Reminder details"
            )

            reminder_date = st.date_input(
                "Reminder date",
                value=date.today(),
                key="reminder_date"
            )

            reminder_time = st.time_input(
                "Reminder time",
                value=datetime.strptime("09:00", "%H:%M").time(),
                key="reminder_time"
            )

            reminder_submit = st.form_submit_button(
                "Save reminder"
            )

            if reminder_submit:

                if not reminder_title.strip():

                    st.error("Enter a reminder title.")

                else:

                    db.create_reminder(
                        title=reminder_title.strip(),
                        reminder_date=reminder_date.isoformat(),
                        reminder_time=reminder_time.strftime("%H:%M"),
                        description=reminder_description
                    )

                    st.success("Reminder saved.")

                    st.rerun()

    st.divider()

    selected_date = st.date_input(
        "View schedule for",
        value=date.today(),
        key="selected_schedule_date"
    )

    events = db.get_schedule_events(
        selected_date.isoformat()
    )

    st.markdown(
        f"### Events for {selected_date.strftime('%d %B %Y')}"
    )

    if events:

        for event in events:

            event_col, delete_col = st.columns([5, 1])

            with event_col:

                st.markdown(
                    f"**{event['start_time']} - "
                    f"{event['end_time']} · {event['title']}**"
                )

                st.caption(
                    f"{event.get('category', 'general').title()} "
                    f"· {event.get('description', '')}"
                )

            with delete_col:

                if st.button(
                    "Delete",
                    key=f"delete_event_{event['id']}"
                ):

                    db.delete_schedule_event(event["id"])

                    st.rerun()

    else:

        st.info("No events scheduled for this date.")

    st.divider()

    st.markdown("### Your reminders")

    reminders = db.get_reminders(
        include_completed=True
    )

    if reminders:

        for reminder in reminders:

            col1, col2, col3 = st.columns([4, 1, 1])

            with col1:

                completed = bool(
                    reminder.get("is_completed")
                )

                prefix = "✓ " if completed else ""

                st.write(
                    f"{prefix}**{reminder['title']}**"
                )

                st.caption(
                    f"{reminder.get('reminder_date', '')} "
                    f"· {reminder.get('reminder_time', '')}"
                )

            with col2:

                if not completed:

                    if st.button(
                        "Done",
                        key=f"reminder_done_{reminder['id']}"
                    ):

                        db.complete_reminder(
                            reminder["id"]
                        )

                        st.rerun()

            with col3:

                if st.button(
                    "Delete",
                    key=f"reminder_delete_{reminder['id']}"
                ):

                    db.delete_reminder(
                        reminder["id"]
                    )

                    st.rerun()

    else:

        st.info("You have no reminders.")

with notes_tab:

    st.subheader("Notes & Information")

    st.write(
        "Store lecture notes, revision materials, research "
        "information and assignment instructions."
    )

    with st.expander("＋ Create a new note", expanded=True):

        with st.form("create_note_form"):

            note_title = st.text_input(
                "Note title"
            )

            note_category = st.selectbox(
                "Category",
                [
                    "lecture",
                    "revision",
                    "assignment",
                    "research",
                    "general"
                ]
            )

            note_content = st.text_area(
                "Note content",
                height=180,
                placeholder="Write or paste your information here..."
            )

            note_summary = st.text_area(
                "Summary or key points",
                height=90
            )

            note_submit = st.form_submit_button(
                "Save note",
                type="primary"
            )

            if note_submit:

                if not note_title.strip():

                    st.error("Enter a note title.")

                else:

                    db.create_note(
                        title=note_title.strip(),
                        content=note_content,
                        category=note_category,
                        summary=note_summary
                    )

                    st.success("Note saved successfully.")

                    st.rerun()

    st.divider()

    search_col, category_col = st.columns([2, 1])

    with search_col:

        note_search = st.text_input(
            "Search your notes",
            placeholder="Search by title or content..."
        )

    with category_col:

        note_filter = st.selectbox(
            "Category",
            [
                "all",
                "lecture",
                "revision",
                "assignment",
                "research",
                "general"
            ]
        )

    notes = db.get_notes(note_filter)

    if note_search.strip():

        search_value = note_search.lower()

        notes = [
            note for note in notes
            if search_value in str(note.get("title", "")).lower()
            or search_value in str(note.get("content", "")).lower()
            or search_value in str(note.get("summary", "")).lower()
        ]

    st.markdown(
        f"### Saved notes ({len(notes)})"
    )

    if not notes:

        st.info("No notes found.")

    for note in notes:

        with st.expander(
            f"{note['title']} · {note.get('category', 'general').title()}"
        ):

            st.caption(
                f"Created: {note.get('created_at', '')}"
            )

            with st.form(f"edit_note_{note['id']}"):

                edit_title = st.text_input(
                    "Title",
                    value=note.get("title", ""),
                    key=f"edit_note_title_{note['id']}"
                )

                categories = [
                    "lecture",
                    "revision",
                    "assignment",
                    "research",
                    "general"
                ]

                current_category = note.get(
                    "category",
                    "general"
                )

                edit_category = st.selectbox(
                    "Category",
                    categories,
                    index=(
                        categories.index(current_category)
                        if current_category in categories
                        else 4
                    ),
                    key=f"edit_note_category_{note['id']}"
                )

                edit_content = st.text_area(
                    "Content",
                    value=note.get("content", ""),
                    height=160,
                    key=f"edit_note_content_{note['id']}"
                )

                edit_summary = st.text_area(
                    "Summary",
                    value=note.get("summary", ""),
                    key=f"edit_note_summary_{note['id']}"
                )

                update_note = st.form_submit_button(
                    "Save changes"
                )

                if update_note:

                    if not edit_title.strip():

                        st.error("Note title cannot be empty.")

                    else:

                        db.update_note(
                            note["id"],
                            edit_title.strip(),
                            edit_content,
                            edit_category,
                            edit_summary
                        )

                        st.success("Note updated.")

                        st.rerun()

            if st.button(
                "Delete note",
                key=f"delete_note_{note['id']}"
            ):

                db.delete_note(note["id"])

                st.success("Note deleted.")

                st.rerun()

            if st.button(
                "Ask Lixco to summarise",
                key=f"summarise_note_{note['id']}"
            ):

                with st.spinner("Lixco is preparing a summary..."):

                    try:

                        prompt = (
                            "Summarise the following study notes. "
                            "Use clear headings and bullet points. "
                            "Only use information provided in the notes.\n\n"
                            + note.get("content", "")
                        )

                        summary = run_agent(prompt)

                        st.markdown(summary)

                    except Exception as error:

                        st.error(
                            f"Unable to summarise this note: {error}"
                        )

st.divider()

st.caption(
    "Lixco · Your academic productivity workspace"
)
