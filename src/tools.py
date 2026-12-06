from src import database


# Описание инструментов, доступных AI-агенту
TOOLS = [
    {
        "type": "function",
        "name": "add_task",
        "description": "Add a new task to the planner.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "category": {"type": ["string", "null"]},
                "deadline": {
                    "type": ["string", "null"],
                    "description": "Deadline in YYYY-MM-DD format."
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"]
                },
                "duration_minutes": {
                    "type": "integer",
                    "description": "Task duration in minutes."
                }
            },
            "required": [
                "title",
                "category",
                "deadline",
                "priority",
                "duration_minutes"
            ],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "get_tasks",
        "description": "Show all saved tasks.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "complete_task",
        "description": "Mark a task as completed.",
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {"type": "integer"}
            },
            "required": ["task_id"],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "update_priority",
        "description": "Change the priority of a task.",
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {"type": "integer"},
                "new_priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"]
                }
            },
            "required": ["task_id", "new_priority"],
            "additionalProperties": False
        },
        "strict": True
    },

    # Добавляем доступное время пользователя
    {
        "type": "function",
        "name": "add_availability",
        "description": (
            "Add available time explicitly provided by the user. "
            "Do not invent available time."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Date in YYYY-MM-DD format."
                },
                "start_time": {
                    "type": "string",
                    "description": "Start time in HH:MM format."
                },
                "end_time": {
                    "type": "string",
                    "description": "End time in HH:MM format."
                }
            },
            "required": [
                "date",
                "start_time",
                "end_time"
            ],
            "additionalProperties": False
        },
        "strict": True
    },

    # Проверяем свободное время
    {
        "type": "function",
        "name": "check_free_time",
        "description": (
            "Check free time based on saved availability "
            "and existing schedule."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Date in YYYY-MM-DD format."
                }
            },
            "required": ["date"],
            "additionalProperties": False
        },
        "strict": True
    },

    # Создаем предварительное расписание
    {
        "type": "function",
        "name": "create_plan",
        "description": (
            "Create a proposed daily or weekly plan based on "
            "pending tasks, deadlines, priorities and free time. "
            "This tool does not save the plan."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "start_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format."
                },
                "end_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format."
                }
            },
            "required": ["start_date", "end_date"],
            "additionalProperties": False
        },
        "strict": True
    },

    # Получаем сохраненное расписание
    {
        "type": "function",
        "name": "get_schedule",
        "description": (
            "Show saved schedule for a specific date "
            "or all dates."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "date": {
                    "type": ["string", "null"],
                    "description": (
                        "Date in YYYY-MM-DD format, "
                        "or null for all dates."
                    )
                }
            },
            "required": ["date"],
            "additionalProperties": False
        },
        "strict": True
    },

    # Проверяем прогресс выполнения задач
    {
        "type": "function",
        "name": "get_progress",
        "description": (
            "Show completed and pending tasks, "
            "completion rate and task duration statistics."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    },

    # Переносим задачи при возникновении конфликта
    {
        "type": "function",
        "name": "reschedule_tasks",
        "description": (
            "Detect schedule conflicts and propose alternative "
            "times when the user becomes unavailable. "
            "This tool does not save any changes."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Conflict date in YYYY-MM-DD format."
                },
                "start_time": {
                    "type": "string",
                    "description": "Busy start time in HH:MM format."
                },
                "end_time": {
                    "type": "string",
                    "description": "Busy end time in HH:MM format."
                },
                "end_date": {
                    "type": "string",
                    "description": "Last date to search for alternative time."
                }
            },
            "required": [
                "date",
                "start_time",
                "end_time",
                "end_date"
            ],
            "additionalProperties": False
        },
        "strict": True
    },
]


# Связываем инструменты с функциями базы данных
TOOL_FUNCTIONS = {
    "add_task": database.add_task,
    "get_tasks": database.get_tasks,
    "complete_task": database.complete_task,
    "update_priority": database.update_priority,
    "add_availability": database.add_availability,
    "check_free_time": database.check_free_time,
    "create_plan": database.create_plan,
    "get_schedule": database.get_schedule,
    "get_progress": database.get_progress,
    "reschedule_tasks": database.reschedule_tasks,
}


# Проверяем название инструмента и выполняем функцию
def execute_tool(tool_name, arguments):

    if tool_name not in TOOL_FUNCTIONS:
        return {
            "success": False,
            "error": "Unknown or unauthorized tool."
        }

    if not isinstance(arguments, dict):
        return {
            "success": False,
            "error": "Invalid tool arguments."
        }

    try:
        result = TOOL_FUNCTIONS[tool_name](**arguments)

        if result is False:
            return {
                "success": False,
                "error": "Task not found."
            }

        return {
            "success": True,
            "result": result
        }

    except (ValueError, TypeError) as error:
        return {
            "success": False,
            "error": str(error)
        }