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
    })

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

    result = execute_tool("complete_task", {"task_id": task_id})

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
    })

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
    })

    assert result["success"] is False
    assert database.get_tasks() == []


# Проверяем обращение к несуществующей задаче
def test_task_not_found():
    result = execute_tool("complete_task", {"task_id": 999})

    assert result["success"] is False


# Week 14


# Проверяем добавление доступного времени
def test_add_availability_tool():
    result = execute_tool("add_availability", {
        "date": "2026-12-07",
        "start_time": "09:00",
        "end_time": "15:00"
    })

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