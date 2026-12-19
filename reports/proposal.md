# Project Proposal — Semester Week 10

## Project Title

AI Smart Personal Planner - Autonomous Task and Time Management Agent

## Problem Description

Many people have difficulties managing their time and daily responsibilities. Students have assignments and exams, employees have work deadlines, and other users have personal tasks.

It can be difficult to organize multiple tasks, choose priorities, and find enough free time.

My project aims to develop an AI-powered personal planner that helps users organize tasks, manage deadlines, and create personalized schedules.

Unlike a basic chatbot, the application will work as an autonomous AI agent. It will be able to break larger goals into smaller steps, use tools to manage tasks, check its progress, and adjust its plan when problems occur.

## Target Users

- University and college students.
- Employees and working professionals.
- People who want to organize household tasks.
- Anyone who wants to manage their time more effectively.

## Selected Difficulty

A — Advanced

The application will use an AI agent that can plan and complete tasks step by step. It will use different tools, remember what it has already done, check the results, and change its plan if something goes wrong. The agent will work with the user's tasks, deadlines, and free time to create and manage schedules.

## Expected Functionality

1. **AI Chat:** Users can communicate with the planner using normal language.
2. **Task Management:** Users can add, view, update, and complete tasks. Task deletion is not currently available through the AI agent.
3. **Deadline Management:** The system can check task deadlines and find urgent tasks.
4. **Free Time Management:** The planner can find free time based on the user's schedule.
5. **Priority Management:** The AI can help users decide which tasks are more important.
6. **Smart Planning:** The AI can create daily and weekly schedules.
7. **Autonomous Actions:** The AI can complete several related actions by using different tools.
8. **Progress Tracking:** The agent can check completed and unfinished tasks.
9. **Plan Updates and adaptation:** The agent can update the schedule when the user's plans change, find another available time, and suggest a new plan.
10. **Execution Control:** The agent can track its actions and stop when the goal is completed or when a limit is reached.

## Proposed Functions

### 1. add_task()

- **Purpose:** Add a new task to the database.
- **Input:** Title, category, deadline, priority, and duration.
- **Output:** Task ID and confirmation.
- **Dependencies:** Python and SQLite.

### 2. get_tasks()

- **Purpose:** Get all saved tasks.
- **Input:** Optional task filters.
- **Output:** List of tasks.
- **Dependencies:** Python and SQLite.

### 3. complete_task()

- **Purpose:** Mark a task as completed.
- **Input:** Task ID.
- **Output:** Success or failure.
- **Dependencies:** Python and SQLite.

### 4. update_priority()

- **Purpose:** Change the priority of a task.
- **Input:** Task ID and new priority.
- **Output:** Update result.
- **Dependencies:** Python and SQLite.

### 5. check_free_time()

- **Purpose:** Find free time in the user's schedule.
- **Input:** Existing tasks and available hours.
- **Output:** Available time slots.
- **Dependencies:** Python and datetime.

### 6. create_plan()

- **Purpose:** Create a study or work schedule.
- **Input:** Tasks, deadlines, priorities, and free time.
- **Output:** Daily or weekly plan.
- **Dependencies:** Python and AI model.

### 7. get_progress()

- **Purpose:** Check how many tasks are completed and how many are still pending.
- **Input:** Saved tasks.
- **Output:** Progress information.
- **Dependencies:** Python and SQLite.

### 8. manage_agent_state()

- **Purpose:** Save the current state of the agent.
- **Input:** Current goal, completed steps, and pending steps.
- **Output:** Updated agent state.
- **Dependencies:** Python.

### 9. execute_plan()

- **Purpose:** Organize and execute several steps to complete a user's goal.
- **Input:** User request and current agent state.
- **Output:** Execution results and final status.
- **Dependencies:** Python, AI model, and agent tools.

### 10. reschedule_tasks()

- **Purpose:** Change the schedule when the user's plans change.
- **Input:** Current tasks, unavailable time, and available time slots.
- **Output:** Updated schedule.
- **Dependencies:** Python, SQLite, and datetime.

### 11. move_task()

- **Purpose:** Move an existing task to another date and time.
- **Input:** Task ID, new date, start time, and end time.
- **Output:** A proposed new schedule or an error message.
- **Dependencies:** Python, SQLite, and datetime.

## Proposed Agent Tools

The AI agent will use the following tools:

**Tool 1: add_task**

Adds new tasks to the database.

**Tool 2: get_tasks**

Gets information about the user's saved tasks.

**Tool 3: complete_task**

Marks selected tasks as completed.

**Tool 4: update_priority**

Changes task priorities.

**Tool 5: check_free_time**

Finds available time for studying or working.

**Tool 6: create_plan**

Creates a schedule based on tasks and available time.

**Tool 7: get_progress**

Checks completed and unfinished tasks.

**Tool 8: reschedule_tasks**

Changes the schedule when the user has new plans or when a conflict occurs.

The AI will choose the right tool based on the user's request. Python will check the tool arguments before executing each action.

The agent will also use the results of previous actions to decide what to do next.

**Internal Functions**

- `manage_agent_state()` — saves the current state of the agent, including completed and pending steps.
- `execute_plan()` — controls the multi-step workflow and coordinates the agent's actions.

## Model Selection

The project uses GPT-6 Luna through the OpenAI API.

The model helps the agent understand user requests, choose tools, create plans, and decide what action to take next.

**Technologies:**

- Python — main programming language.
- OpenAI API — AI integration and tool calling.
- SQLite — database for saving tasks.
- Python datetime — working with dates and time.
- Pytest — testing the application.
- python-dotenv — storing API keys.
- GitHub — saving and managing project versions.

The API key will be stored in a `.env` file and will not be uploaded to GitHub.

## Architecture

The application will work in the following way:

```text
             USER
               |
               v
          AI CHAT AGENT
               |
               v
           GPT-6 LUNA
               |
               v
        UNDERSTAND THE GOAL
               |
               v
         CREATE A PLAN
               |
               v
         SELECT A TOOL
               |
               v
         CHECK PERMISSIONS
               |
               v
         EXECUTE THE TOOL
               |
               v
        SQLITE DATABASE
               |
               v
        GET THE RESULT
               |
               v
        UPDATE AGENT STATE
               |
               v
       CHECK IF GOAL IS DONE
               |
          +----+----+
          |         |
         NO        YES
          |         |
          v         v
       NEXT STEP   FINISH
```

**Workflow:**

1. The user sends a request.
2. The AI understands the user's goal.
3. The agent creates a plan with several steps.
4. The AI selects the right tools.
5. Python checks the tool arguments and permissions.
6. The selected tool performs the action.
7. The agent receives the result.
8. The agent updates its current state.
9. If something goes wrong, the agent can try another approach.
10. The agent stops when the goal is completed or the execution limit is reached.

The application will have limits on the number of steps and retries to prevent endless execution.

## Example Requests

### Example 1 - Study Planning

**User:** "I have a mathematics exam in five days. Help me prepare."

**Expected behavior:** The agent checks saved tasks, finds free time, creates a study plan, and saves the tasks after the user approves it.

### Example 2 - Multiple Tasks

**User:** "I have Python homework and two exams this week. Organize my schedule."

**Expected behavior:** The agent checks deadlines, compares task priorities, and creates a schedule with several steps.

### Example 3 - Schedule Changes

**User:** "I planned to study mathematics on Thursday, but I decided to go to a party. I still need at least three hours to prepare for my exam."

**Expected behavior:** The agent checks the current schedule, finds available time, and suggests moving the mathematics tasks to another day. If there is not enough free time, it offers other options. The agent updates the schedule only after the user approves the changes.

### Example 4 - Progress Tracking

**User:** "Check my progress and organize my remaining tasks."

**Expected behavior:** The agent gets saved tasks, checks completed work, and creates a new plan for unfinished tasks.

## Evaluation Plan

I will test the application using automated tests and practical examples.

I plan to create at least 16 automated tests.

The tests will check:

1. Adding a new task.
2. Getting saved tasks.
3. Completing a task.
4. Updating task priority.
5. Finding free time.
6. Creating a schedule.
7. Selecting the correct tool.
8. Executing multiple steps.
9. Updating the agent's state.
10. Changing a plan when a conflict occurs.
11. Rescheduling tasks after the user's plans change.
12. Stopping when the goal is completed.
13. Rejecting unauthorized tool calls.
14. Rejecting incorrect tool arguments.
15. Stopping execution after reaching the maximum step limit.
16. Stopping repeated attempts after reaching the maximum retry limit.

At least four tests will focus on safety and guardrails.

I will also check if the agent uses real database results and completes user requests correctly.

## Weekly Milestones

### Week 10 — November 2–8, 2026
**Proposal and Planning**

- Select the project topic and difficulty level.
- Define the problem and target users.
- Describe application functionality.
- Plan functions and agent tools.
- Design the architecture.
- Prepare the evaluation plan.
- Complete the project proposal.

### Week 11 — November 9–15, 2026
**Initial LLM Integration**

- Set up the Python environment.
- Install the required libraries.
- Connect the OpenAI API.
- Create a simple AI chat.
- Test the first LLM request.
- Document the setup process.

### Week 12 — November 16–22, 2026
**Core Functionality**

- Create the SQLite database.
- Implement task creation and retrieval.
- Implement deadline management.
- Add availability management.
- Add input validation and initial tests.

### Week 13 — November 23–29, 2026
**Tool Integration**

- Define LLM-callable tools.
- Connect tools to the LLM.
- Implement real tool execution.
- Validate tool arguments.
- Test tool selection and responses.

### Week 14 — November 30–December 6, 2026
**Agent Workflow**

- Add multi-step task execution.
- Implement agent state management.
- Allow the agent to make decisions based on tool results.
- Implement personalized schedule generation.
- Add task priority analysis.
- Implement schedule updates and rescheduling.
- Demonstrate the complete workflow.
- Select a recent research paper about AI agents or LLMs.

### Week 15 — December 7–13, 2026
**Reliability and Guardrails**

- Add execution step and retry limits.
- Prevent unauthorized tool execution.
- Handle invalid dates and time intervals.
- Prevent schedule conflicts.
- Handle missing task information.
- Add error handling for API and database failures.
- Add at least four guardrail tests.
- Expand automated tests to at least 16.

### Week 16 — December 14–20, 2026
**Evaluation and Improvement**

- Run the complete test suite.
- Record test results.
- Analyze scheduling errors.
- Improve agent responses and tool selection.
- Update project documentation.
- Prepare the final report.

### Week 17 — December 21–22, 2026
**Final Submission and Defense**

- Complete the final project documentation.
- Update the README and reports.
- Prepare the research paper presentation.
- Prepare a working project demonstration.
- Run final tests.
- Review the project against Level A requirements.
- Submit the GitHub repository link.
- Submit the final commit hash.
- Explain the architecture and tools during the defense.

## AI Assistance Disclosure

I used ChatGPT to help organize the project idea, prepare the proposal, and plan the architecture. I will review, implement, test, and explain the final application myself.