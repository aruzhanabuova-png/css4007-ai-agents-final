# Semester Week 17 Progress Report

I prepared this report on 20 December 2026 because of my exam schedule. It covers the work completed by 20 December.

## Completed Work

During Week 17, I continued testing my AI Smart Personal Planner.

First, I tested the schedule generation feature. At first, the AI returned an empty schedule. After checking the code, I found that the existing tasks were already scheduled.

To test it again, I added a new task. The AI successfully created a schedule and saved it after my confirmation.

I also tested moving tasks to different times. The AI rejected unavailable time and accepted a valid time.

Then, I checked if the updated schedule was saved correctly.

I completed four security tests:
1. Prompt Injection.
2. Unauthorized Tool Calls.
3. Confirmation Bypass.
4. Execution Limits.

All four tests passed.

I also studied my selected research paper about PSE. I reviewed its main ideas, methodology, experiments and results. I started preparing the research presentation.

## Important Commits

- Previous commit: `447f136`
- Description: Week 16: Test and improve AI Smart Personal Planner.
- Week 17 commit: Pending.

## Current Functionality

My AI Smart Personal Planner can:

- Add and show tasks.
- Complete tasks.
- Change priorities and deadlines.
- Save available time.
- Check free time.
- Create schedules.
- Find schedule conflicts.
- Move tasks to another time.
- Show task progress.
- Remember previous messages during a session.
- Ask for confirmation before making changes.
- Block unauthorized actions.
- Protect against prompt injection.
- Stop after five tool calls.

The project uses SQLite to save tasks and schedules.

## Problems Encountered

I needed to check if the AI could move tasks outside the user's available time.

## Solutions

I tested different time periods. The AI rejected unavailable time and accepted a valid time.

## What I Learned

This week, I learned how to test AI agents in different situations.

I improved my understanding of scheduling, tool selection, user confirmation and security.

I also learned how planning, selection and execution affect the performance of AI agents.

## Next Week

## Next Week

I still need to finish my project and prepare for the final defense.

I need to make the final commit, push it to GitHub and submit my repository link and commit hash.

I also need to finish my 10-slide presentation and practice my 5–7 minute speech.

For the defense, I will show my project, explain how it works, demonstrate the four security tests and answer questions.