import src.database as database
import pytest
from src import database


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

# Проверяем получение расписания
def test_get_schedule(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    assert database.get_schedule() == []


# Проверяем расчет свободного времени
def test_check_free_time(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "15:00")

    result = database.check_free_time("2026-12-07")

    assert result["total_free_minutes"] == 360
    assert result["free_intervals"] == [
        {
            "start_time": "09:00",
            "end_time": "15:00",
            "duration_minutes": 360
        }
    ]


# Проверяем исключение занятого времени
def test_check_free_time_with_schedule(monkeypatch, tmp_path):
    import sqlite3

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "15:00")

    task_id = database.add_task(
        "Study Math", "Study", "2026-12-10", "high", 120
    )

    # Добавляем тестовую запись в расписание
    with sqlite3.connect(database.DB_PATH) as connection:
        connection.execute("""
            INSERT INTO schedule
            (task_id, date, start_time, end_time)
            VALUES (?, ?, ?, ?)
        """, (task_id, "2026-12-07", "10:00", "12:00"))

    result = database.check_free_time("2026-12-07")

    assert result["total_free_minutes"] == 240
    assert result["free_intervals"] == [
        {
            "start_time": "09:00",
            "end_time": "10:00",
            "duration_minutes": 60
        },
        {
            "start_time": "12:00",
            "end_time": "15:00",
            "duration_minutes": 180
        }
    ]


# Проверяем отсутствие доступного времени
def test_check_free_time_empty(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    result = database.check_free_time("2026-12-07")

    assert result["total_free_minutes"] == 0
    assert result["free_intervals"] == []


# Проверяем пересекающиеся интервалы
def test_check_free_time_overlapping(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "12:00")
    database.add_availability("2026-12-07", "11:00", "15:00")

    result = database.check_free_time("2026-12-07")

    assert result["total_free_minutes"] == 360
    assert len(result["free_intervals"]) == 1


# Проверяем неправильный формат даты
def test_check_free_time_invalid_date():
    with pytest.raises(ValueError):
        database.check_free_time("07-12-2026")

# Проверяем создание дневного расписания
def test_create_daily_plan(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "15:00")

    database.add_task(
        "Study Math", "Study", "2026-12-10", "high", 120
    )

    result = database.create_plan("2026-12-07", "2026-12-07")

    assert result["total_planned_minutes"] == 120
    assert len(result["plan"]) == 1
    assert result["plan"][0]["start_time"] == "09:00"
    assert result["plan"][0]["end_time"] == "11:00"
    assert result["unscheduled_tasks"] == []
    assert database.get_schedule() == []


# Проверяем создание недельного расписания
def test_create_weekly_plan(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "10:00")
    database.add_availability("2026-12-08", "10:00", "12:00")

    database.add_task(
        "AI Project", "Study", "2026-12-13", "high", 180
    )

    result = database.create_plan("2026-12-07", "2026-12-13")

    assert result["total_planned_minutes"] == 180
    assert len(result["plan"]) == 2
    assert result["plan"][0]["date"] == "2026-12-07"
    assert result["plan"][1]["date"] == "2026-12-08"
    assert result["unscheduled_tasks"] == []


# Проверяем учет дедлайна
def test_create_plan_deadline(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-09", "09:00", "12:00")

    database.add_task(
        "Math Exam", "Study", "2026-12-08", "high", 120
    )

    result = database.create_plan("2026-12-07", "2026-12-10")

    assert result["plan"] == []
    assert result["unscheduled_tasks"][0]["remaining_minutes"] == 120


# Проверяем порядок приоритетов при одинаковом дедлайне
def test_create_plan_priority(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "12:00")

    database.add_task(
        "Marketing", "Study", "2026-12-10", "low", 60
    )

    database.add_task(
        "AI Project", "Study", "2026-12-10", "high", 120
    )

    result = database.create_plan("2026-12-07", "2026-12-07")

    assert result["plan"][0]["title"] == "AI Project"
    assert result["plan"][1]["title"] == "Marketing"
    assert result["plan"][0]["end_time"] == "11:00"
    assert result["plan"][1]["start_time"] == "11:00"


# Проверяем исключение выполненных задач
def test_create_plan_completed_task(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "12:00")

    task_id = database.add_task(
        "Homework", "Study", "2026-12-10", "medium", 60
    )

    database.complete_task(task_id)

    result = database.create_plan("2026-12-07", "2026-12-07")

    assert result["plan"] == []
    assert result["total_planned_minutes"] == 0
    assert result["unscheduled_tasks"] == []


# Проверяем нехватку свободного времени
def test_create_plan_insufficient_time(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "10:00")

    database.add_task(
        "Prepare for Exam", "Study", "2026-12-10", "high", 180
    )

    result = database.create_plan("2026-12-07", "2026-12-07")

    assert result["total_planned_minutes"] == 60
    assert result["unscheduled_tasks"][0]["remaining_minutes"] == 120


# Проверяем учет существующего расписания
def test_create_plan_existing_schedule(monkeypatch, tmp_path):
    import sqlite3

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "12:00")

    task_id = database.add_task(
        "Study Math", "Study", "2026-12-10", "high", 120
    )

    with sqlite3.connect(database.DB_PATH) as connection:
        connection.execute("""
            INSERT INTO schedule
            (task_id, date, start_time, end_time)
            VALUES (?, ?, ?, ?)
        """, (task_id, "2026-12-07", "09:00", "10:00"))

    result = database.create_plan("2026-12-07", "2026-12-07")

    assert result["total_planned_minutes"] == 60
    assert result["plan"][0]["start_time"] == "10:00"
    assert result["plan"][0]["end_time"] == "11:00"
    assert result["unscheduled_tasks"] == []


# Проверяем неправильный период
def test_create_plan_invalid_dates():
    with pytest.raises(ValueError):
        database.create_plan("2026-12-10", "2026-12-07")

# Подготавливаем временную базу для тестов расписания
@pytest.fixture
def schedule_db(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    database.add_availability("2026-12-07", "09:00", "15:00")

    task_id = database.add_task(
        "Study Math", "Study", "2026-12-10", "high", 120
    )

    return task_id


# Проверяем успешное сохранение плана
def test_save_plan(schedule_db):

    result = database.create_plan("2026-12-07", "2026-12-07")

    saved = database.save_plan(result["plan"])

    assert saved["saved_count"] == 1
    assert len(database.get_schedule()) == 1

    free_time = database.check_free_time("2026-12-07")

    assert free_time["total_free_minutes"] == 240


# Проверяем пересечение задач
def test_save_plan_conflict(schedule_db):

    result = database.create_plan("2026-12-07", "2026-12-07")
    database.save_plan(result["plan"])

    with pytest.raises(ValueError, match="Schedule conflict"):
        database.save_plan(result["plan"])

    assert len(database.get_schedule()) == 1


# Проверяем время вне доступного интервала
def test_save_plan_outside_availability(schedule_db):

    plan = [{
        "task_id": schedule_db,
        "date": "2026-12-07",
        "start_time": "07:00",
        "end_time": "09:00"
    }]

    with pytest.raises(ValueError, match="outside user availability"):
        database.save_plan(plan)


# Проверяем нарушение дедлайна
def test_save_plan_after_deadline(schedule_db):

    database.add_availability("2026-12-11", "09:00", "15:00")

    plan = [{
        "task_id": schedule_db,
        "date": "2026-12-11",
        "start_time": "09:00",
        "end_time": "11:00"
    }]

    with pytest.raises(ValueError, match="after its deadline"):
        database.save_plan(plan)


# Проверяем несуществующую задачу
def test_save_plan_task_not_found(schedule_db):

    plan = [{
        "task_id": 999,
        "date": "2026-12-07",
        "start_time": "09:00",
        "end_time": "11:00"
    }]

    with pytest.raises(ValueError, match="Task not found"):
        database.save_plan(plan)


# Проверяем выполненную задачу
def test_save_plan_completed_task(schedule_db):

    database.complete_task(schedule_db)

    plan = [{
        "task_id": schedule_db,
        "date": "2026-12-07",
        "start_time": "09:00",
        "end_time": "11:00"
    }]

    with pytest.raises(ValueError, match="already completed"):
        database.save_plan(plan)


# Проверяем превышение длительности задачи
def test_save_plan_duration_exceeded(schedule_db):

    plan = [{
        "task_id": schedule_db,
        "date": "2026-12-07",
        "start_time": "09:00",
        "end_time": "12:00"
    }]

    with pytest.raises(ValueError, match="Task duration exceeded"):
        database.save_plan(plan)


# Проверяем отмену изменений при ошибке
def test_save_plan_rollback(schedule_db):

    plan = [
        {
            "task_id": schedule_db,
            "date": "2026-12-07",
            "start_time": "09:00",
            "end_time": "10:00"
        },
        {
            "task_id": schedule_db,
            "date": "2026-12-07",
            "start_time": "09:30",
            "end_time": "10:30"
        }
    ]

    with pytest.raises(ValueError, match="Schedule conflict"):
        database.save_plan(plan)

    assert database.get_schedule() == []

# Проверяем прогресс при отсутствии задач
def test_get_progress_empty(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.create_database()

    result = database.get_progress()

    assert result["total_tasks"] == 0
    assert result["completed_tasks"] == 0
    assert result["pending_tasks"] == 0
    assert result["completion_rate"] == 0
    assert result["completed_minutes"] == 0
    assert result["pending_minutes"] == 0


# Проверяем невыполненные задачи
def test_get_progress_pending(schedule_db):

    result = database.get_progress()

    assert result["total_tasks"] == 1
    assert result["completed_tasks"] == 0
    assert result["pending_tasks"] == 1
    assert result["completion_rate"] == 0
    assert result["pending_minutes"] == 120


# Проверяем частичное выполнение задач
def test_get_progress_partial(schedule_db):

    database.add_task(
        "AI Project", "Study", "2026-12-12", "high", 180
    )

    database.complete_task(schedule_db)

    result = database.get_progress()

    assert result["total_tasks"] == 2
    assert result["completed_tasks"] == 1
    assert result["pending_tasks"] == 1
    assert result["completion_rate"] == 50
    assert result["completed_minutes"] == 120
    assert result["pending_minutes"] == 180


# Проверяем полное выполнение задач
def test_get_progress_completed(schedule_db):

    database.complete_task(schedule_db)

    result = database.get_progress()

    assert result["total_tasks"] == 1
    assert result["completed_tasks"] == 1
    assert result["pending_tasks"] == 0
    assert result["completion_rate"] == 100
    assert result["completed_minutes"] == 120
    assert result["pending_minutes"] == 0

# Подготавливаем расписание для проверки переноса
def prepare_reschedule(monkeypatch, tmp_path):

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test.db"
    )

    database.create_database()

    database.add_task(
        "Study Mathematics",
        "Study",
        "2026-12-10",
        "high",
        120
    )

    database.add_availability(
        "2026-12-07",
        "09:00",
        "15:00"
    )

    result = database.create_plan(
        "2026-12-07",
        "2026-12-07"
    )

    database.save_plan(result["plan"])


# Проверяем обнаружение конфликта
def test_reschedule_conflict(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    result = database.reschedule_tasks(
        "2026-12-07",
        "09:00",
        "11:00",
        "2026-12-07"
    )

    assert len(result["conflicts"]) == 1
    assert result["can_reschedule"] is True


# Проверяем перенос задачи на другое время
def test_reschedule_same_day(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    result = database.reschedule_tasks(
        "2026-12-07",
        "09:00",
        "11:00",
        "2026-12-07"
    )

    assert result["plan"][0]["start_time"] == "11:00"
    assert result["plan"][0]["end_time"] == "13:00"
    assert result["plan"][0]["duration_minutes"] == 120


# Проверяем перенос задачи на следующий день
def test_reschedule_next_day(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    database.add_availability(
        "2026-12-08",
        "10:00",
        "14:00"
    )

    result = database.reschedule_tasks(
        "2026-12-07",
        "09:00",
        "15:00",
        "2026-12-08"
    )

    assert result["can_reschedule"] is True
    assert result["plan"][0]["date"] == "2026-12-08"
    assert result["plan"][0]["start_time"] == "10:00"
    assert result["plan"][0]["end_time"] == "12:00"


# Проверяем нехватку свободного времени
def test_reschedule_insufficient_time(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    result = database.reschedule_tasks(
        "2026-12-07",
        "09:00",
        "14:00",
        "2026-12-07"
    )

    assert result["can_reschedule"] is False
    assert result["unscheduled_tasks"][0]["remaining_minutes"] == 60


# Проверяем соблюдение дедлайна
def test_reschedule_deadline(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    database.add_availability(
        "2026-12-11",
        "09:00",
        "15:00"
    )

    result = database.reschedule_tasks(
        "2026-12-07",
        "09:00",
        "15:00",
        "2026-12-11"
    )

    assert result["can_reschedule"] is False
    assert result["plan"] == []


# Проверяем отсутствие конфликта
def test_reschedule_no_conflict(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    result = database.reschedule_tasks(
        "2026-12-07",
        "13:00",
        "14:00",
        "2026-12-07"
    )

    assert result["conflicts"] == []
    assert result["plan"] == []


# Проверяем, что предложение не изменяет базу данных
def test_reschedule_without_confirmation(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    original_schedule = database.get_schedule()

    database.reschedule_tasks(
        "2026-12-07",
        "09:00",
        "11:00",
        "2026-12-07"
    )

    assert database.get_schedule() == original_schedule


# Проверяем неправильный временной интервал
def test_reschedule_invalid_time():

    import pytest

    with pytest.raises(ValueError):

        database.reschedule_tasks(
            "2026-12-07",
            "12:00",
            "09:00",
            "2026-12-07"
        )

# Проверяем успешное сохранение переноса
def test_save_rescheduled_plan(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    proposal = database.reschedule_tasks(
        "2026-12-07", "09:00", "11:00", "2026-12-07"
    )

    result = database.save_rescheduled_plan(proposal)

    schedule = database.get_schedule()

    assert result["removed_count"] == 1
    assert result["saved_count"] == 1
    assert len(schedule) == 1
    assert schedule[0][3] == "11:00"
    assert schedule[0][4] == "13:00"


# Проверяем учет занятого времени
def test_reschedule_busy_time(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    proposal = database.reschedule_tasks(
        "2026-12-07", "09:00", "11:00", "2026-12-07"
    )

    database.save_rescheduled_plan(proposal)

    result = database.check_free_time("2026-12-07")

    assert result["total_free_minutes"] == 120
    assert result["free_intervals"][0]["start_time"] == "13:00"
    assert result["free_intervals"][0]["end_time"] == "15:00"


# Проверяем отказ при нехватке времени
def test_save_reschedule_insufficient_time(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    original_schedule = database.get_schedule()

    proposal = database.reschedule_tasks(
        "2026-12-07", "09:00", "14:00", "2026-12-07"
    )

    with pytest.raises(ValueError):
        database.save_rescheduled_plan(proposal)

    assert database.get_schedule() == original_schedule


# Проверяем защиту от повторного сохранения
def test_save_reschedule_duplicate(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    proposal = database.reschedule_tasks(
        "2026-12-07", "09:00", "11:00", "2026-12-07"
    )

    database.save_rescheduled_plan(proposal)

    with pytest.raises(ValueError):
        database.save_rescheduled_plan(proposal)

    assert len(database.get_schedule()) == 1


# Проверяем откат изменений при ошибке
def test_save_reschedule_rollback(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    original_schedule = database.get_schedule()
    original_free_time = database.check_free_time("2026-12-07")

    proposal = database.reschedule_tasks(
        "2026-12-07", "09:00", "11:00", "2026-12-07"
    )

    # Создаем неправильный интервал
    proposal["plan"][0]["start_time"] = "14:00"
    proposal["plan"][0]["end_time"] = "16:00"

    with pytest.raises(ValueError):
        database.save_rescheduled_plan(proposal)

    assert database.get_schedule() == original_schedule

    assert database.check_free_time(
        "2026-12-07"
    ) == original_free_time


# Проверяем защиту от изменения продолжительности
def test_save_reschedule_duration(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    original_schedule = database.get_schedule()

    proposal = database.reschedule_tasks(
        "2026-12-07", "09:00", "11:00", "2026-12-07"
    )

    proposal["plan"][0]["end_time"] = "12:00"

    with pytest.raises(ValueError):
        database.save_rescheduled_plan(proposal)

    assert database.get_schedule() == original_schedule


# Проверяем запрет планирования на занятое время
def test_save_plan_busy_conflict(monkeypatch, tmp_path):

    prepare_reschedule(monkeypatch, tmp_path)

    proposal = database.reschedule_tasks(
        "2026-12-07", "09:00", "11:00", "2026-12-07"
    )

    database.save_rescheduled_plan(proposal)

    task_id = database.add_task(
        "Study AI",
        "Study",
        "2026-12-10",
        "high",
        60
    )

    plan = [{
        "task_id": task_id,
        "date": "2026-12-07",
        "start_time": "09:00",
        "end_time": "10:00"
    }]

    with pytest.raises(ValueError, match="Busy time conflict"):
        database.save_plan(plan)

# WEEK 15 — INPUT VALIDATION

# 1. Проверяем неправильный тип названия задачи
def test_invalid_title_type():

    with pytest.raises(ValueError, match="Task title"):
        database.add_task(
            123, "Study", "2026-12-10", "high", 60
        )


# 2. Проверяем неправильный тип категории
def test_invalid_category_type():

    with pytest.raises(ValueError, match="Category"):
        database.add_task(
            "Study Math", 123, "2026-12-10", "high", 60
        )


# 3. Проверяем строгий формат даты
def test_strict_date_format():

    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        database.validate_date("2026-12-7")


# 4. Проверяем строгий формат времени
def test_strict_time_format():

    with pytest.raises(ValueError, match="HH:MM"):
        database.validate_time("9:00")


# 5. Проверяем отсутствие обязательной даты
def test_missing_required_date():

    with pytest.raises(ValueError):
        database.add_availability(
            None, "09:00", "12:00"
        )


# 6. Проверяем неправильные идентификаторы задач
def test_invalid_task_id():

    for task_id in [0, -1, "1", True, None]:

        with pytest.raises(ValueError, match="Task ID"):
            database.complete_task(task_id)

        with pytest.raises(ValueError, match="Task ID"):
            database.update_priority(task_id, "high")

        with pytest.raises(ValueError, match="Task ID"):
            database.update_deadline(task_id, "2026-12-10")

        with pytest.raises(ValueError, match="Task ID"):
            database.delete_task(task_id)


# 7. Проверяем неправильную структуру расписания
def test_invalid_schedule_item(schedule_db):

    with pytest.raises(ValueError, match="Invalid schedule item"):
        database.save_plan(["invalid"])

    assert database.get_schedule() == []


# 8. Проверяем отсутствие обязательных полей
def test_missing_schedule_fields(schedule_db):

    plan = [{
        "task_id": schedule_db,
        "date": "2026-12-07"
    }]

    with pytest.raises(ValueError, match="Missing schedule fields"):
        database.save_plan(plan)

    assert database.get_schedule() == []


# 9. Проверяем ограничение периода планирования
def test_planning_period_limit():

    with pytest.raises(ValueError, match="31 days"):
        database.create_plan(
            "2026-12-01", "2027-01-01"
        )


# 10. Проверяем ограничение периода переноса
def test_reschedule_period_limit():

    with pytest.raises(ValueError, match="31 days"):
        database.reschedule_tasks(
            "2026-12-01",
            "09:00",
            "11:00",
            "2027-01-01"
        )


# 11. Проверяем неправильное предложение переноса
def test_invalid_reschedule_proposal():

    with pytest.raises(ValueError, match="Invalid reschedule proposal"):
        database.save_rescheduled_plan(None)

    with pytest.raises(ValueError, match="Missing reschedule fields"):
        database.save_rescheduled_plan({})


# 12. Проверяем повторное сохранение занятого времени
def test_duplicate_busy_time(monkeypatch, tmp_path):

    import sqlite3

    prepare_reschedule(monkeypatch, tmp_path)

    proposal = database.reschedule_tasks(
        "2026-12-07",
        "13:00",
        "14:00",
        "2026-12-07"
    )

    database.save_rescheduled_plan(proposal)

    with pytest.raises(ValueError, match="Busy time is already saved"):
        database.save_rescheduled_plan(proposal)

    # Проверяем количество записей занятого времени
    with sqlite3.connect(database.DB_PATH) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM busy_time"
        ).fetchone()[0]

    assert count == 1
    assert len(database.get_schedule()) == 1