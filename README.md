# Lixco
### AI-Assisted Student Productivity Workspace

Lixco is a student productivity application designed to help learners organise academic tasks, manage deadlines, plan schedules and keep important study information in one workspace.

It combines a Streamlit interface, Python application logic, SQLite database storage and a locally running AI assistant powered by Ollama and Qwen 2.5 3B.

## 1. Key Features

### Dashboard
- View overall task progress.
- Monitor pending and completed tasks.
- Identify overdue tasks.
- Review upcoming deadlines.
- View task priority distribution.

### AI Assistant
- Interact with a locally hosted language model.
- Create academic tasks using natural language.
- Retrieve existing tasks.
- Update and complete tasks.
- Prioritise outstanding tasks.
- Generate study-plan suggestions.

### Task Manager
- Create and manage academic tasks.
- Set deadlines and priorities.
- Update task information and status.
- Mark tasks as completed.
- Divide larger tasks into smaller subtasks.

### Schedule Planner
- Create and manage scheduled activities.
- Organise activities by date and time.
- Detect overlapping schedule events.
- Manage in-app reminders.

### Notes & Information
- Save and organise study notes.
- Categorise information.
- Edit and delete saved notes.
- Keep useful academic information in one place.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | User interface |
| SQLite | Database |
| Ollama | Local AI model runtime |
| Qwen 2.5 3B | Language model |
| LangChain | AI integration |
| LangGraph | AI agent orchestration |
| Pandas | Data processing |
| pypdf | PDF text extraction |

## 3. Project Structure

```text
SmartStudentAgent/
│
├── app.py
├── agent.py
├── tools.py
├── db.py
├── requirements.txt
├── README.md
│
├── database/
│   └── student_tasks.db
│
└── .streamlit/
    └── config.toml
```

The database is created and initialised by the application's database module.

## 4. Requirements

- Windows 10 or Windows 11.
- Python 3.10 or a compatible version.
- Visual Studio Code.
- Ollama.
- Qwen 2.5 3B model.
- Internet access for initial software and model installation.

## 5. Installation on Windows

### Step 1: Download the project

Open the project folder in Visual Studio Code.

### Step 2: Create a virtual environment

Open the VS Code terminal:

```powershell
python -m venv .venv311
```

Activate it:

```powershell
.\.venv311\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Install and configure Ollama

Download Ollama from:

https://ollama.com/download

Open PowerShell and download the model:

```powershell
ollama pull qwen2.5:3b
```

Confirm installation:

```powershell
ollama list
```

### Step 5: Run Lixco

Ensure Ollama is running, then execute:

```powershell
streamlit run app.py
```

The application should open in your browser.

## 6. AI Architecture

The AI assistant uses the following workflow:

1. A student enters a request.
2. The request is passed to the LangGraph agent.
3. The agent uses the locally running Qwen model.
4. The agent selects an appropriate registered task tool.
5. The tool interacts with the application's database functions.
6. The result is returned to the user.

The six registered task tools are:

- create_student_task
- view_student_tasks
- update_student_task
- complete_student_task
- prioritize_student_tasks
- generate_study_plan

Other application features use their own Python and database functions.

## 7. Database

Lixco uses SQLite for local data storage.

The database supports:

- Tasks
- Subtasks
- Schedule events
- Reminders
- Notes
- Activity logs

The database file is located in:

```text
database/student_tasks.db
```

Keep a backup before changing database code or migrating the application.

## 8. Running the Application

Start Ollama and ensure the required model is available.

Activate the virtual environment:

```powershell
.\.venv311\Scripts\Activate.ps1
```

Start the application:

```powershell
streamlit run app.py
```

## 9. Current Limitations

- The AI assistant currently has six registered task-management tools.
- Reminders are managed inside the application; they are not operating-system push notifications.
- The schedule planner does not automatically synchronise with external calendars.
- The current application is designed primarily for individual local use.
- AI-generated recommendations should be reviewed by the student.

## 10. Future Improvements

- Extend the AI agent with scheduling, notes and reminder tools.
- Introduce user authentication.
- Add cloud database storage and synchronisation.
- Add external calendar integration.
- Introduce email or push notifications.
- Add data export and automated backups.
- Improve testing and monitoring.

## 11. Project Purpose

Lixco demonstrates how Python, database management, local language models and agent orchestration can be combined to build a practical student productivity application.

**Lixco: Stay organised. Focus on what matters. Make consistent progress.**

