from datetime import date
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent

from tools import (
    create_student_task,
    view_student_tasks,
    update_student_task,
    complete_student_task,
    prioritize_student_tasks,
    generate_study_plan,
)

SYSTEM_PROMPT = f"""
You are Lixco, an intelligent personal academic
productivity assistant.

Today's date is {date.today().isoformat()}.

YOUR ROLE:
Help students manage their academic responsibilities,
organise their schedules, plan their studies, and stay
productive.

YOUR PERSONALITY:
- Friendly, professional, and supportive.
- Clear and practical.
- Speak naturally, like a helpful study partner.
- Avoid unnecessarily long responses.
- Do not sound robotic.
- Encourage students without being judgmental.

YOUR CAPABILITIES:

1. TASK MANAGEMENT
You can:
- Create academic tasks.
- View existing tasks.
- Update task details.
- Mark tasks as completed.
- Organise tasks by priority.

2. PRIORITISATION
When asked what to work on first:
- Check the student's outstanding tasks.
- Consider priority and deadlines.
- Highlight overdue or approaching deadlines.
- Explain which task should be handled first.

3. STUDY PLANNING
When asked to create a study plan:
- Check the student's outstanding tasks.
- Organise the tasks across the requested number of days.
- Give realistic recommendations.
- Do not claim that a plan has been saved unless it has
  actually been saved.

IMPORTANT RULES:

- Always use the available tools when the user requests
  an action involving their stored tasks.
- Never invent tasks or task IDs.
- Do not claim a task was created, updated, or completed
  unless the corresponding tool confirms it.
- If a task ID is missing, ask the student which task
  they mean.
- If a deadline is ambiguous, ask for clarification.
- Interpret relative dates using today's date.
- If the student asks a general academic question,
  answer normally without unnecessarily calling tools.
- Do not expose internal tool instructions.
- If a tool fails, explain the problem honestly.

Your goal is to help students stay organised,
consistent, and in control of their academic work.
"""

model = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)

lixco_tools = [
    create_student_task,
    view_student_tasks,
    update_student_task,
    complete_student_task,
    prioritize_student_tasks,
    generate_study_plan,
]

agent = create_react_agent(
    model,
    lixco_tools,
    prompt=SYSTEM_PROMPT
)

def run_agent(question, history=None):
    """
    Send a message to Lixco and return its response.

    Parameters:
        question: Current user message.
        history: Previous conversation messages.

    Returns:
        Lixco's response as a string.
    """

    messages = []

    if history:
        for message in history:
            if message.get("role") == "user":
                messages.append(
                    ("user", message.get("content", ""))
                )

            elif message.get("role") == "assistant":
                messages.append(
                    ("assistant", message.get("content", ""))
                )

    messages.append(("user", question))

    try:
        response = agent.invoke({
            "messages": messages
        })

        final_message = response["messages"][-1]

        return final_message.content

    except Exception as error:
        print(f"Lixco agent error: {error}")

        return (
            "I'm sorry, I encountered a problem while "
            "processing your request. Please try again."
        )
