import src.database as database
import pytest


# Проверяем, что новая задача сохраняется в базе данных
def test_add_task(tmp_path, monkeypatch):

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    task_id = database.add_task(
        "Math homework", "Study", "2026-11-25", "high", 60
    )

    tasks = database.get_tasks()

    assert task_id == 1
    assert len(tasks) == 1
    assert tasks[0][1] == "Math homework"
    assert tasks[0][4] == "high"


# Проверяем, что нельзя добавить задачу без названия
def test_empty_title():

    with pytest.raises(ValueError):
        database.add_task("", "Study", "2026-11-25", "high", 60)


# Проверяем, что неправильный приоритет вызывает ошибку
def test_invalid_priority():

    with pytest.raises(ValueError):
        database.add_task(
            "Math homework", "Study", "2026-11-25", "urgent", 60
        )


# Проверяем, что время выполнения должно быть положительным
def test_invalid_duration():

    with pytest.raises(ValueError):
        database.add_task(
            "Math homework", "Study", "2026-11-25", "high", -30
        )


# Проверяем, что задача получает статус completed
def test_complete_task(tmp_path, monkeypatch):

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    task_id = database.add_task(
        "Math homework", "Study", "2026-11-25", "high", 60
    )

    result = database.complete_task(task_id)
    tasks = database.get_tasks()

    assert result is True
    assert tasks[0][6] == "completed"


# Проверяем изменение приоритета задачи
def test_update_priority(tmp_path, monkeypatch):

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    task_id = database.add_task(
        "Math homework", "Study", "2026-11-25", "high", 60
    )

    result = database.update_priority(task_id, "low")
    tasks = database.get_tasks()

    assert result is True
    assert tasks[0][4] == "low"


# Проверяем удаление задачи из базы данных
def test_delete_task(tmp_path, monkeypatch):

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    task_id = database.add_task(
        "Math homework", "Study", "2026-11-25", "high", 60
    )

    result = database.delete_task(task_id)
    tasks = database.get_tasks()

    assert result is True
    assert len(tasks) == 0


# Проверяем, что неправильная дата вызывает ошибку
def test_invalid_deadline():

    with pytest.raises(ValueError):
        database.add_task(
            "Math homework", "Study", "wrong-date", "high", 60
        )


# Проверяем изменение дедлайна задачи
def test_update_deadline(tmp_path, monkeypatch):

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    task_id = database.add_task(
        "Math homework", "Study", "2026-11-25", "high", 60
    )

    result = database.update_deadline(task_id, "2026-11-30")
    tasks = database.get_tasks()

    assert result is True
    assert tasks[0][3] == "2026-11-30"


# Проверяем неправильный новый дедлайн
def test_invalid_update_deadline():

    with pytest.raises(ValueError):
        database.update_deadline(1, "wrong-date")


# Проверяем сохранение свободного времени
def test_add_availability(tmp_path, monkeypatch):

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    availability_id = database.add_availability(
        "2026-12-01", "09:00", "12:00"
    )

    availability = database.get_availability()

    assert availability_id == 1
    assert len(availability) == 1
    assert availability[0][1] == "2026-12-01"
    assert availability[0][2] == "09:00"
    assert availability[0][3] == "12:00"


# Проверяем получение свободного времени по дате
def test_get_availability_by_date(tmp_path, monkeypatch):

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-01", "09:00", "12:00")
    database.add_availability("2026-12-02", "14:00", "17:00")

    availability = database.get_availability("2026-12-01")

    assert len(availability) == 1
    assert availability[0][1] == "2026-12-01"


# Проверяем неправильный формат времени
def test_invalid_availability_time():

    with pytest.raises(ValueError):
        database.add_availability(
            "2026-12-01", "wrong-time", "12:00"
        )


# Проверяем, что время окончания позже времени начала
def test_availability_end_before_start():

    with pytest.raises(ValueError):
        database.add_availability(
            "2026-12-01", "15:00", "12:00"
        )


# Проверяем неправильную дату свободного времени
def test_invalid_availability_date():

    with pytest.raises(ValueError):
        database.add_availability(
            "wrong-date", "09:00", "12:00"
        )