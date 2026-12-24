# Lixco

Lixco is a local productivity workspace built with Streamlit, LangGraph, Ollama and SQLite.

## Features
- Task capture, editing, prioritisation and a three-stage task board.
- Weekly planner with overlap detection.
- In-app reminders (the app must be open to display due reminders).
- Information Hub for PDF, TXT and Markdown notes.
- Lixco AI agent for task management, study planning, task breakdown, scheduling and note organisation.
- Activity history.

## Setup (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull qwen2.5:3b
streamlit run app.py
```

Keep Ollama running while using Lixco.

## Existing data
Lixco reuses `database/student_tasks.db`, the database from your existing SmartStudentAgent project. It adds the new tables and an `updated_at` column while preserving your existing tasks.

## Limitations
- Reminders are in-app and are shown when Lixco is open. They are not operating-system push notifications.
- Calendar entries are stored locally in SQLite, not synced to Google Calendar.
- AI scheduling and summaries are suggestions unless a database tool confirms that an item was saved.
