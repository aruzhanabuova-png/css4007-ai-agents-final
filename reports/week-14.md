# Semester Week 14 Progress Report

## Completed Work

- Implemented daily and weekly planning based on deadlines, priorities, and available time.
- Added `schedule` and `busy_time` tables to the SQLite database.
- Implemented free time calculation and progress tracking.
- Added agent state management and conversation memory.
- Implemented plan confirmation and cancellation.
- Added conflict detection and automatic rescheduling.
- Connected six new tools to the AI agent. The planner now has 10 tools.
- Added 65 new automated tests.
- Successfully passed all 93 automated tests.
- Tested the planning and rescheduling workflow using the real AI model.
- Selected a research paper: **PSE: Analyzing Long-Horizon LLM Agents by Decomposing Tool Use into Planning, Selection, and Execution (2026).**

Research paper: https://arxiv.org/abs/2611.36134

I selected this paper because it studies three important components of AI agents: planning, tool selection, and execution. These components are directly related to my planner's workflow.

## Important Commits

- Commit hash: `07596e7`
- Description: Week 14: Implement planning and rescheduling workflow
- Link: https://github.com/aruzhanabuova-png/css4007-ai-agents-final/commit/07596e7

## Current Functionality

My planner can now:

- Add, view, and complete tasks.
- Update task priorities.
- Store user availability.
- Calculate free time.
- Create daily and weekly schedules.
- Track task completion progress.
- Remember previous messages during the current session.
- Detect scheduling conflicts.
- Find alternative time slots.
- Save or cancel proposed schedules based on user confirmation.
- Perform multi-step tool execution.

For example, during manual testing, the agent detected a conflict between a mathematics study task and a meeting from 09:00 to 11:00. It moved the study task to 11:00–13:00 after my confirmation and correctly calculated the remaining two hours of free time.

## Problems Encountered

- Existing tasks could conflict with new busy periods.
- There could be insufficient free time to reschedule tasks.
- Proposed schedules needed protection against saving without confirmation.
- One agent memory test initially failed because of incorrect mock response arguments.
- Conversation memory is currently limited to one session.

## Solutions

- Added a separate table for busy time.
- Implemented conflict detection and alternative time search.
- Added deadline and duration validation.
- Required user confirmation before saving schedules.
- Used database transactions to prevent incomplete schedule updates.
- Corrected the mock response in the agent memory test.
- Added automated tests for normal cases, invalid inputs, and conflict scenarios.

Testing results:

| Test file | Passed tests |
|---|---:|
| `test_database.py` | 56 |
| `test_tools.py` | 14 |
| `test_agent.py` | 23 |
| **Total** | **93** |

Command: `python -m pytest -v`

Result: `93 passed in 8.82s`

## What I Learned

- How to manage agent state and conversation history.
- How to calculate available time using database records.
- How to create schedules based on task deadlines and priorities.
- How to detect and resolve scheduling conflicts.
- How to use database transactions to save changes safely.
- How to implement human confirmation in an AI agent workflow.
- How to test agent behavior using mock AI responses.
- How reasoning and tool execution are connected in AI agents.

## Next Week

- Improve agent reliability and safety.
- Strengthen tool argument validation.
- Improve error handling.
- Implement retry limits.
- Test additional guardrail scenarios.
- Review scheduling edge cases.
- Continue studying the selected PSE research paper.