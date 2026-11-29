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
    }
]

# Связываем названия инструментов с функциями базы данных
TOOL_FUNCTIONS = {
    "add_task": database.add_task,
    "get_tasks": database.get_tasks,
    "complete_task": database.complete_task,
    "update_priority": database.update_priority
}


# Проверяем название инструмента и выполняем нужную функцию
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