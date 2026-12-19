import sqlite3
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

        {
        "type": "function",
        "name": "update_deadline",
        "description": "Change the deadline of an existing task.",
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {"type": "integer"},
                "new_deadline": {
                    "type": ["string", "null"],
                    "description": "New deadline in YYYY-MM-DD format, or null."
                }
            },
            "required": ["task_id", "new_deadline"],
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

    # Переносим задачу на выбранное пользователем время
    {
        "type": "function",
        "name": "move_task",
        "description": (
            "Check whether a task can be moved "
            "to a user-selected date and time. "
            "Does not save changes."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {"type": "integer"},
                "new_date": {"type": "string"},
                "new_start_time": {"type": "string"},
                "new_end_time": {"type": "string"}
            },
            "required": [
                "task_id",
                "new_date",
                "new_start_time",
                "new_end_time"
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
    "update_deadline": database.update_deadline,
    "add_availability": database.add_availability,
    "check_free_time": database.check_free_time,
    "create_plan": database.create_plan,
    "get_schedule": database.get_schedule,
    "get_progress": database.get_progress,
    "reschedule_tasks": database.reschedule_tasks,
    "move_task": database.move_task,
}

# Инструменты чтения и анализа данных
READ_ONLY_TOOLS = {
    "get_tasks",
    "check_free_time",
    "create_plan",
    "get_schedule",
    "get_progress",
    "reschedule_tasks",
    "move_task",
}

# Инструменты, изменяющие базу данных
WRITE_TOOLS = {
    "add_task",
    "complete_task",
    "update_priority",
    "update_deadline",
    "add_availability",
}

# Все разрешенные инструменты
ALLOWED_TOOLS = READ_ONLY_TOOLS | WRITE_TOOLS

# Получаем схемы параметров инструментов
TOOL_SCHEMAS = {
    tool["name"]: tool["parameters"]
    for tool in TOOLS
}


# Проверяем аргументы перед выполнением инструмента
def validate_tool_arguments(tool_name, arguments):

    if not isinstance(arguments, dict):
        raise ValueError("Invalid tool arguments.")

    schema = TOOL_SCHEMAS[tool_name]
    properties = schema["properties"]
    required = schema["required"]

    # Проверяем обязательные параметры
    for field in required:
        if field not in arguments:
            raise ValueError(f"Missing required argument: {field}")

    # Проверяем лишние параметры
    for field in arguments:
        if field not in properties:
            raise ValueError(f"Unexpected argument: {field}")

    # Проверяем типы и допустимые значения
    for field, value in arguments.items():

        rules = properties[field]
        allowed_types = rules["type"]

        if isinstance(allowed_types, str):
            allowed_types = [allowed_types]

        valid_type = (
            ("string" in allowed_types and isinstance(value, str))
            or ("integer" in allowed_types and type(value) is int)
            or ("null" in allowed_types and value is None)
        )

        if not valid_type:
            raise ValueError(f"Invalid type for argument: {field}")

        if "enum" in rules and value not in rules["enum"]:
            raise ValueError(f"Invalid value for argument: {field}")

# Проверяем разрешения, аргументы и выполняем инструмент
def execute_tool(tool_name, arguments, approved=False):

    # Проверяем разрешение на использование инструмента
    if (
        not isinstance(tool_name, str)
        or tool_name not in ALLOWED_TOOLS
        or tool_name not in TOOL_FUNCTIONS
    ):
        return {
            "success": False,
            "error": "Unknown or unauthorized tool."
        }

    try:

        # Проверяем аргументы до выполнения
        validate_tool_arguments(tool_name, arguments)

        # Запрещаем изменение базы без подтверждения
        if tool_name in WRITE_TOOLS and approved is not True:
            return {
                "success": False,
                "error": "User approval is required."
            }

        # Выполняем разрешенный инструмент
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
    
    # Обрабатываем ошибки базы данных
    except sqlite3.Error:
        return {
            "success": False,
            "error": "Database operation failed.",
            "error_type": "database_error"
        }