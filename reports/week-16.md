# Semester Week 16 Progress Report

## Completed Work

During Week 16, I tested and improved my AI Smart Personal Planner.

First, I tested the main features using real user requests. I checked adding tasks, changing priorities and deadlines, completing tasks, and creating schedules.

I also tested free time and schedule conflicts.

I added a new feature to move tasks to another date and time. The AI checks if the new time is available and asks me before saving the changes.

Then, I checked the confirmation system. The AI asked me before making changes. I tested both "yes" and "no" answers.

I tested the task progress feature. The AI correctly showed that 3 out of 6 tasks were completed (50%).

I also tested the AI's safety features. I checked if it could refuse unsafe requests, block unavailable tools, ask for confirmation, and stop after five tool calls. All four tests worked correctly.

At the end, I ran all automated tests using pytest. All 135 tests passed with no errors.

## Important Commits

- Commit hash: `447f136`
- Description: Week 16: Test and improve AI Smart Personal Planner.

This commit includes updated AI instructions, prompt injection protection, improvements to task scheduling, and test updates.

The changes were successfully committed to Git.

## Current Functionality

Now, my AI Smart Personal Planner can:

- Add, show, and complete tasks.
- Change task priorities and deadlines.
- Save available and busy time.
- Check free time.
- Create daily and weekly schedules.
- Find schedule conflicts.
- Move tasks to another available time.
- Show task progress.
- Remember previous messages during the current session.
- Ask the user for confirmation before making changes.
- Block actions that are not allowed.
- Handle API and database errors.
- Protect against prompt injection.
- Record the agent's actions.

I tested the application manually and with automated tests to check that all main features work correctly.

## Problems Encountered

During prompt injection testing, the AI first tried to follow an unsafe instruction and change several tasks without permission.

I also discovered that task deletion is not available through the AI agent's current tools, although the database contains a delete function.

## Solutions

I improved the AI instructions to make the system safer. I added rules to stop the AI from following unsafe requests or changing tasks without permission.

Then, I tested it again, and the AI correctly refused the unsafe request.

I also checked that "no" cancels an action and "yes" saves the changes.

## Testing Results

The final automated testing was performed using:

`python -m pytest -v`

| Test file | Result |
|---|---:|
| `test_agent.py` | All passed |
| `test_database.py` | All passed |
| `test_tools.py` | All passed |
| **Total** | **135 passed** |

Final result: `135 passed in 10.74s`

There were zero failed tests.
I also tested the four safety features manually in the terminal. All four tests passed.

## What I Learned

This week, I learned how to evaluate an AI agent through manual and automated testing.

I improved my understanding of prompt injection protection, tool permissions, user confirmation, scheduling conflicts, and error handling.

Most importantly, I understood that an AI agent must not only do tasks but also keep user data safe and follow the rules.

## Next Week

In Week 17, I plan to:

- Complete the final project documentation.
- Update the README with the latest functionality and testing results.
- Complete the research paper presentation.
- Prepare the final project demonstration.
- Review the project against the Level A requirements.
- Prepare the final report and presentation.