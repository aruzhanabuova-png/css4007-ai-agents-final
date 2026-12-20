# Final Report

## Fork URL and Final Commit Hash

GitHub Fork URL: https://github.com/aruzhanabuova-png/css4007-ai-agents-final

Final Commit Hash: 9122e5a8463729636b0923c2f16e5dfeac8fd17c

## Demonstrated Level and Functionality

My project is an AI Smart Personal Planner.

It helps users manage tasks and create schedules using natural language.

The project includes task management, scheduling, free time checking, progress tracking and task rescheduling.

It also has security features such as user confirmation, tool permissions and prompt injection protection.

## Setup and Execution

The project uses Python, Streamlit, OpenAI API and SQLite.

To run the project:

1. Clone the repository.
2. Create a virtual environment.
3. Install the required libraries.
4. Add the API key to the `.env` file.
5. Run the application.

Commands:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run src/main.py
```

To run tests:

```powershell
python -m pytest -v
```

## Architecture and Decisions

The project has three main files.

**main.py** — connects the AI agent with the Streamlit interface.

**tools.py** — contains the tools that the AI can use.

**database.py** — saves and manages tasks, availability and schedules using SQLite.

I chose SQLite because it is simple and suitable for this project.

I used Streamlit to create the interface and the OpenAI API to process user requests.

## Evaluation Results and Limitations

I tested the project using automated and manual tests.

During Week 16, I ran:

`python -m pytest -v`

Results:

- `test_agent.py` — passed.
- `test_database.py` — passed.
- `test_tools.py` — passed.
- Total: 135 tests passed.
- No failed tests.

During Week 17, I completed four additional manual security tests. All four passed.

I also tested schedule creation, time availability, task moving and saving changes.

**Limitations:**

- The application needs an internet connection and an API key.
- Task deletion is not available through the AI agent.
- Users must add their available time before the AI can create a schedule.
- The AI may need more information if a request is unclear.

## Tool Selection Evidence (A)

The AI agent uses predefined tools to perform user requests.

The available tools are described in `tools.py`.

The `TOOL_FUNCTIONS` dictionary connects the tools to database functions.

For example:

- `add_task` — adds a task.
- `get_tasks` — shows tasks.
- `create_plan` — creates a schedule.
- `move_task` — moves a task.
- `get_schedule` — shows the saved schedule.

I also tested an unavailable tool called `send_email`. The AI correctly refused to use it.

## State, Multi-step Trace, and Guardrails (A)

The application uses session state to keep the conversation and agent information.

The `manage_agent_state()` function manages the agent's state.

The `add_trace()` function records the agent's actions and results.

The project also includes:

- Prompt injection protection.
- Tool permission checks.
- User confirmation before saving changes.
- A limit of five tool calls.
- Error handling.

I tested four security situations manually. All four tests passed.

## Research Paper and Presentation (A)

I selected the research paper:

**PSE: Analyzing Long-Horizon LLM Agents by Decomposing Tool Use into Planning, Selection, and Execution.**

The paper studies three parts of AI agents:

1. Planning — deciding what to do.
2. Selection — choosing the right tool.
3. Execution — performing the action.

The authors tested 600 tasks using AutomationBench.

The main result showed that planning had the strongest effect on task success.

This paper is related to my project because my AI Personal Planner also uses planning, tool selection and execution.

I reviewed the paper and studied its methodology, experiments, results and limitations. I also prepared the material for my research presentation.

## AI Assistance Disclosure

I used ChatGPT to help me understand code, find errors, improve the AI agent and prepare tests.

I checked the code, ran the tests and reviewed the results myself.