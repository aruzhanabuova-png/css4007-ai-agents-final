# Semester Week 13 Progress Report

## Completed Work

This week, I connected the AI model to the database functions of my AI Smart Personal Planner.

I created four tools that allow the AI to add tasks, view saved tasks, complete tasks, and change their priorities.

I also updated the main Python file so that the AI can choose and use these tools based on the user's request.

I tested all four tools with real requests. For example, I asked the AI to find my task and change its priority. The AI first found the task in the database and then updated its priority.

I also added basic validation, error handling, and a limit of five tool calls per request.

This week, I wrote 13 new automated tests. Together with the 15 tests from Week 12, my project now has 28 tests. All 28 tests passed successfully.

## Important Commits

This week, I mainly worked on these files:

- `src/main.py` — connected the AI model to the tools and added multi-step execution.
- `src/tools.py` — created four AI tools and added basic validation.
- `tests/test_tools.py` — added 8 tests for tool execution.
- `tests/test_agent.py` — added 5 tests for the agent's logic.

**Git Commit:**

- `20d1ef2` — Week 13: Integrate AI tools and multi-step agent execution.

The changes were successfully committed and pushed to GitHub as my Week 13 progress.

## Current Functionality

Right now, my planner can use four tools:

- `add_task` — adds a new task.
- `get_tasks` — shows saved tasks.
- `complete_task` — marks a task as completed.
- `update_priority` — changes a task's priority.

The AI can choose a tool based on the user's request. It can also use several tools to complete one request and give an answer based on real data from the database.

My planner can reject unknown tools and handle incorrect arguments. I also added a limit on tool calls to prevent the agent from running endlessly.

## Problems Encountered

One challenge was connecting the AI model to my Python functions.

I also needed to make sure that the AI would not use unauthorized tools or save incorrect task information.

Another challenge was testing the agent without using API tokens every time.

## Solutions

I created a separate file for the tools and connected them to the database functions.

I added basic checks for tool names and arguments.

I also used mock responses to test the agent without sending real requests to OpenAI.

After that, I ran all 28 automated tests, and they passed successfully.

## What I Learned

This week, I learned how tool calling works and how to connect an AI model to Python functions.

I learned how to return tool results to the AI and how an agent can use several tools to complete a task.

I also learned how to test the agent's logic using mock responses.

## Next Week

Next week, I want to focus on the planning part of my AI Smart Personal Planner.

I plan to:

- Add tools for checking available time.
- Create daily and weekly schedules.
- Improve the agent's state management.
- Work on schedule conflicts and rescheduling tasks.
- Select a research paper related to my project.