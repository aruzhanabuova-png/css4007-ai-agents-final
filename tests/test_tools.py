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