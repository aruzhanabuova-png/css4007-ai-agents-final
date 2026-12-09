# Semester Week 12 Progress Report

## Completed Work

This week, I worked on the main functions of my AI Smart Personal Planner.

First, I created a SQLite database to store tasks. Then, I wrote Python functions to add, view, complete, and delete tasks.

I also added functions to change task priorities and deadlines, save available time, and view free time on specific dates.

I added input checks to prevent incorrect dates, empty task names, invalid priorities, negative durations, and incorrect time intervals.

At first, I wrote 8 automated tests using pytest. After adding new functions, I increased the number of tests to 15. All 15 tests passed successfully.

I also switched from GPT-4.1-mini to GPT-6 Luna and tested the new model with a study planning request.

After reviewing the project requirements, I decided to change my project level from C to A.

## Important Commits

This week, I mainly worked on these files:

- `src/database.py` — implemented database and task management functions.
- `tests/test_database.py` — added 15 automated tests for database functions.
- `requirements.txt` — added pytest.
- `src/main.py` — updated the AI model to GPT-6 Luna.
- `README.md` — updated the project description and selected level.
- `reports/proposal.md` — updated the project plan for Level A.

**Git Commits:**

- `0117d06` — Week 12: Implement task management and database tests.
- `f57bfb5` — Update AI model to GPT-6 Luna and documentation.

Both commits were successfully pushed to GitHub.

## Current Functionality

Right now, my planner can save tasks with their names, categories, deadlines, priorities, and estimated durations.

It can also show saved tasks, mark them as completed, change their priorities and deadlines, and delete them.

My planner can save and show the user's available time on different dates.

The AI assistant can generate study plans using GPT-6 Luna. However, it is not connected to the database functions yet. For now, these parts work separately.

## Problems Encountered

One challenge was making sure that my planner would not accept incorrect information.

Another challenge was testing the database functions without changing or deleting real tasks.

I also needed to update my project plan to meet Level A requirements.

## Solutions

I added simple input checks to my Python functions.

I used temporary databases to test the functions without affecting the main database.

I ran all 15 tests using pytest, and they passed successfully.

I also updated my proposal and README to match Level A requirements.

## What I Learned

This week, I learned how to work with SQLite databases and write SQL queries in Python.
I learned how to store tasks, update deadlines, manage priorities, and save available time.
I also learned how to write automated tests and check if my functions work correctly.

## Next Week

Next week, I want to connect my database functions to the AI assistant.

I plan to:

- Define tools for the AI agent.
- Connect the tools to the AI model.
- Allow the AI to select and use tools.
- Check tool arguments before execution.
- Test tool selection and execution.