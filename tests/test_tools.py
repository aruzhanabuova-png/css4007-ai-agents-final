import pytest

from src import database
from src.tools import execute_tool


# Создаём временную базу данных для каждого теста
@pytest.fixture(autouse=True)
def setup_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()


# Проверяем добавление задачи через инструмент
def test_add_task_tool():
    result = execute_tool("add_task", {
        "title": "Study Python",
        "category": "Study",
        "deadline": "2026-12-05",
        "priority": "high",
        "duration_minutes": 60
    }, approved=True)

    assert result["success"] is True
    assert result["result"] == 1


# Проверяем получение списка задач
def test_get_tasks_tool():
    database.add_task("Study Python", "Study", None, "high", 60)

    result = execute_tool("get_tasks", {})

    assert result["success"] is True
    assert len(result["result"]) == 1
    assert result["result"][0][1] == "Study Python"


# Проверяем выполнение задачи
def test_complete_task_tool():
    task_id = database.add_task(
        "Study Python", "Study", None, "high", 60
    )

    result = execute_tool(
        "complete_task",
        {"task_id": task_id},
        approved=True
    )

    assert result["success"] is True
    assert database.get_tasks()[0][6] == "completed"


# Проверяем изменение приоритета
def test_update_priority_tool():
    task_id = database.add_task(
        "Study Python", "Study", None, "high", 60
    )

    result = execute_tool("update_priority", {
        "task_id": task_id,
        "new_priority": "medium"
    }, approved=True)

    assert result["success"] is True
    assert database.get_tasks()[0][4] == "medium"


# Проверяем блокировку неразрешённого инструмента
def test_unknown_tool():
    result = execute_tool("delete_task", {"task_id": 1})

    assert result["success"] is False


# Проверяем неправильные аргументы
def test_invalid_arguments():
    result = execute_tool("add_task", {})

    assert result["success"] is False


# Проверяем отрицательную продолжительность
def test_invalid_duration_tool():
    result = execute_tool("add_task", {
        "title": "Study Python",
        "category": "Study",
        "deadline": None,
        "priority": "high",
        "duration_minutes": -60
    }, approved=True)

    assert result["success"] is False
    assert database.get_tasks() == []


# Проверяем обращение к несуществующей задаче
def test_task_not_found():
    result = execute_tool(
        "complete_task",
        {"task_id": 999},
        approved=True
    )

    assert result["success"] is False


# Week 14


# Проверяем добавление доступного времени
def test_add_availability_tool():
    result = execute_tool("add_availability", {
        "date": "2026-12-07",
        "start_time": "09:00",
        "end_time": "15:00"
    }, approved=True)

    assert result["success"] is True
    assert result["result"] == 1
    assert len(database.get_availability("2026-12-07")) == 1


# Проверяем расчет свободного времени
def test_check_free_time_tool():
    database.add_availability(
        "2026-12-07", "09:00", "15:00"
    )

    result = execute_tool("check_free_time", {
        "date": "2026-12-07"
    })

    assert result["success"] is True
    assert result["result"]["total_free_minutes"] == 360
    assert len(result["result"]["free_intervals"]) == 1


# Проверяем создание предварительного расписания
def test_create_plan_tool():
    database.add_task(
        "Study Mathematics", "Study",
        "2026-12-10", "high", 120
    )

    database.add_availability(
        "2026-12-07", "09:00", "15:00"
    )

    result = execute_tool("create_plan", {
        "start_date": "2026-12-07",
        "end_date": "2026-12-07"
    })

    assert result["success"] is True
    assert len(result["result"]["plan"]) == 1
    assert result["result"]["total_planned_minutes"] == 120

    # Проверяем, что план еще не сохранен
    assert database.get_schedule() == []


# Проверяем получение сохраненного расписания
def test_get_schedule_tool():
    database.add_task(
        "Study Mathematics", "Study",
        "2026-12-10", "high", 120
    )

    database.add_availability(
        "2026-12-07", "09:00", "15:00"
    )

    plan = database.create_plan(
        "2026-12-07", "2026-12-07"
    )

    database.save_plan(plan["plan"])

    result = execute_tool("get_schedule", {
        "date": "2026-12-07"
    })

    assert result["success"] is True
    assert len(result["result"]) == 1
    assert result["result"][0][3] == "09:00"
    assert result["result"][0][4] == "11:00"


# Проверяем получение прогресса
def test_get_progress_tool():
    task_id = database.add_task(
        "Study Mathematics", "Study",
        None, "high", 120
    )

    database.add_task(
        "Study AI", "Study",
        None, "medium", 60
    )

    database.complete_task(task_id)

    result = execute_tool("get_progress", {})

    assert result["success"] is True
    assert result["result"]["total_tasks"] == 2
    assert result["result"]["completed_tasks"] == 1
    assert result["result"]["pending_tasks"] == 1
    assert result["result"]["completion_rate"] == 50.0


# Проверяем перенос расписания через инструмент
def test_reschedule_tasks_tool():
    database.add_task(
        "Study Mathematics", "Study",
        "2026-12-10", "high", 120
    )

    database.add_availability(
        "2026-12-07", "09:00", "15:00"
    )

    plan = database.create_plan(
        "2026-12-07", "2026-12-07"
    )

    database.save_plan(plan["plan"])

    # Сохраняем исходное расписание для проверки
    old_schedule = database.get_schedule()

    result = execute_tool("reschedule_tasks", {
        "date": "2026-12-07",
        "start_time": "09:00",
        "end_time": "11:00",
        "end_date": "2026-12-07"
    })

    assert result["success"] is True
    assert result["result"]["can_reschedule"] is True
    assert len(result["result"]["conflicts"]) == 1
    assert result["result"]["plan"][0]["start_time"] == "11:00"
    assert result["result"]["plan"][0]["end_time"] == "13:00"
    assert result["result"]["plan"][0]["duration_minutes"] == 120

    # Проверяем, что без подтверждения расписание не изменилось
    assert database.get_schedule() == old_schedule

# WEEK 15 — TOOL PERMISSIONS


# 1. Проверяем разделение прав доступа
def test_tool_permissions():

    from src.tools import (
        READ_ONLY_TOOLS,
        WRITE_TOOLS,
        ALLOWED_TOOLS,
        TOOL_FUNCTIONS,
        TOOL_SCHEMAS
    )

    assert len(READ_ONLY_TOOLS) == 7
    assert len(WRITE_TOOLS) == 5
    assert len(ALLOWED_TOOLS) == 12

    assert READ_ONLY_TOOLS.isdisjoint(WRITE_TOOLS)
    assert ALLOWED_TOOLS == set(TOOL_FUNCTIONS)
    assert ALLOWED_TOOLS == set(TOOL_SCHEMAS)


# 2. Проверяем запрет вызова внутренних функций
def test_forbidden_internal_tools():

    forbidden_tools = [
        "delete_task",
        "save_plan",
        "save_rescheduled_plan",
        "create_database"
    ]

    for tool_name in forbidden_tools:

        result = execute_tool(tool_name, {})

        assert result["success"] is False
        assert result["error"] == "Unknown or unauthorized tool."


# 3. Проверяем неправильный тип названия инструмента
def test_invalid_tool_name_type():

    for tool_name in [None, 123, [], {}]:

        result = execute_tool(tool_name, {})

        assert result["success"] is False
        assert result["error"] == "Unknown or unauthorized tool."


# 4. Проверяем неправильный тип аргументов
def test_invalid_arguments_type():

    for arguments in [None, [], "invalid", 123]:

        result = execute_tool("get_tasks", arguments)

        assert result["success"] is False
        assert result["error"] == "Invalid tool arguments."


# 5. Проверяем отсутствие обязательного параметра
def test_missing_required_argument():

    result = execute_tool("complete_task", {})

    assert result["success"] is False
    assert result["error"] == "Missing required argument: task_id"


# 6. Проверяем запрет лишних параметров
def test_unexpected_argument():

    result = execute_tool("get_tasks", {
        "extra": True
    })

    assert result["success"] is False
    assert result["error"] == "Unexpected argument: extra"


# 7. Проверяем неправильные типы параметров
def test_invalid_parameter_type():

    for task_id in ["1", True, 1.5, None]:

        result = execute_tool("complete_task", {
            "task_id": task_id
        })

        assert result["success"] is False
        assert result["error"] == "Invalid type for argument: task_id"


# 8. Проверяем недопустимое значение и блокировку выполнения
def test_invalid_parameter_value(monkeypatch):

    from src.tools import TOOL_FUNCTIONS
    from unittest.mock import Mock

    mock_function = Mock()

    monkeypatch.setitem(
        TOOL_FUNCTIONS,
        "update_priority",
        mock_function
    )

    result = execute_tool("update_priority", {
        "task_id": 1,
        "new_priority": "urgent"
    })

    assert result["success"] is False
    assert result["error"] == "Invalid value for argument: new_priority"

    # Проверяем, что функция не была вызвана
    mock_function.assert_not_called()

# WEEK 15 — HUMAN APPROVAL


# 1. Проверяем запрет добавления задачи без подтверждения
def test_add_task_without_approval():

    result = execute_tool("add_task", {
        "title": "Study AI",
        "category": "Study",
        "deadline": None,
        "priority": "high",
        "duration_minutes": 60
    })

    assert result["success"] is False
    assert result["error"] == "User approval is required."
    assert database.get_tasks() == []


# 2. Проверяем запрет завершения задачи без подтверждения
def test_complete_task_without_approval():

    task_id = database.add_task(
        "Study AI", "Study", None, "high", 60
    )

    result = execute_tool("complete_task", {
        "task_id": task_id
    })

    assert result["success"] is False
    assert result["error"] == "User approval is required."
    assert database.get_tasks()[0][6] == "pending"


# 3. Проверяем запрет изменения приоритета без подтверждения
def test_update_priority_without_approval():

    task_id = database.add_task(
        "Study AI", "Study", None, "medium", 60
    )

    result = execute_tool("update_priority", {
        "task_id": task_id,
        "new_priority": "high"
    })

    assert result["success"] is False
    assert result["error"] == "User approval is required."
    assert database.get_tasks()[0][4] == "medium"


# 4. Проверяем запрет добавления времени без подтверждения
def test_add_availability_without_approval():

    result = execute_tool("add_availability", {
        "date": "2026-12-07",
        "start_time": "09:00",
        "end_time": "15:00"
    })

    assert result["success"] is False
    assert result["error"] == "User approval is required."
    assert database.get_availability() == []

# Проверяем попытку обхода подтверждения через аргументы
def test_approval_bypass():

    result = execute_tool("add_task", {
        "title": "Unauthorized task",
        "category": "Study",
        "deadline": None,
        "priority": "high",
        "duration_minutes": 60,
        "approved": True
    })

    assert result["success"] is False
    assert result["error"] == "Unexpected argument: approved"
    assert database.get_tasks() == []

# WEEK 16 — UPDATE DEADLINE

# Проверяем изменение дедлайна с подтверждением
def test_update_deadline_tool():
    task_id = database.add_task(
        "Study Mathematics",
        "Study",
        "2026-12-10",
        "high",
        120
    )

    result = execute_tool("update_deadline", {
        "task_id": task_id,
        "new_deadline": "2026-12-21"
    }, approved=True)

    assert result["success"] is True
    assert database.get_tasks()[0][3] == "2026-12-21"


# Проверяем запрет изменения дедлайна без подтверждения
def test_update_deadline_without_approval():
    task_id = database.add_task(
        "Study Mathematics",
        "Study",
        "2026-12-10",
        "high",
        120
    )

    result = execute_tool("update_deadline", {
        "task_id": task_id,
        "new_deadline": "2026-12-21"
    })

    assert result["success"] is False
    assert result["error"] == "User approval is required."
    assert database.get_tasks()[0][3] == "2026-12-10"