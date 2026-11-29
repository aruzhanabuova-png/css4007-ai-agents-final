import sqlite3
from pathlib import Path
from datetime import datetime

# Путь к базе данных
DB_PATH = Path(__file__).resolve().parent.parent / ".private" / "planner.db"


def create_database():
    # Создаем папку для хранения данных
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Подключаемся к базе данных
    with sqlite3.connect(DB_PATH) as connection:

        # Таблица задач
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT,
                deadline TEXT,
                priority TEXT DEFAULT 'medium',
                duration_minutes INTEGER,
                status TEXT DEFAULT 'pending'
            )
        """)

        # Таблица свободного времени
        connection.execute("""
            CREATE TABLE IF NOT EXISTS availability (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL
            )
        """)

    print("Database created successfully!")


# Проверяем формат даты
def validate_date(date):
    if date is not None:
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except (ValueError, TypeError):
            raise ValueError("Date must be in YYYY-MM-DD format.")


# Добавляем новую задачу
def add_task(title, category, deadline, priority, duration_minutes):

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Task title cannot be empty.")

    validate_date(deadline)

    if priority not in ["low", "medium", "high"]:
        raise ValueError("Priority must be low, medium, or high.")

    if type(duration_minutes) is not int or duration_minutes <= 0:
        raise ValueError("Duration must be a positive integer.")

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            INSERT INTO tasks
            (title, category, deadline, priority, duration_minutes)
            VALUES (?, ?, ?, ?, ?)
        """, (title.strip(), category, deadline, priority, duration_minutes))

        task_id = cursor.lastrowid

    return task_id


# Получаем все сохраненные задачи
def get_tasks():

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("SELECT * FROM tasks")
        tasks = cursor.fetchall()

    return tasks


# Отмечаем задачу как выполненную
def complete_task(task_id):

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            UPDATE tasks
            SET status = 'completed'
            WHERE id = ?
        """, (task_id,))

    return cursor.rowcount > 0


# Изменяем приоритет задачи
def update_priority(task_id, new_priority):

    if new_priority not in ["low", "medium", "high"]:
        raise ValueError("Invalid priority.")

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            UPDATE tasks
            SET priority = ?
            WHERE id = ?
        """, (new_priority, task_id))

    return cursor.rowcount > 0


# Изменяем дедлайн задачи
def update_deadline(task_id, new_deadline):

    validate_date(new_deadline)

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            UPDATE tasks
            SET deadline = ?
            WHERE id = ?
        """, (new_deadline, task_id))

    return cursor.rowcount > 0


# Удаляем задачу
def delete_task(task_id):

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            DELETE FROM tasks
            WHERE id = ?
        """, (task_id,))

    return cursor.rowcount > 0


# Сохраняем свободный временной интервал
def add_availability(date, start_time, end_time):

    validate_date(date)

    # Проверяем формат времени
    try:
        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")
    except (ValueError, TypeError):
        raise ValueError("Time must be in HH:MM format.")

    # Время окончания должно быть позже начала
    if end <= start:
        raise ValueError("End time must be later than start time.")

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            INSERT INTO availability (date, start_time, end_time)
            VALUES (?, ?, ?)
        """, (date, start_time, end_time))

        availability_id = cursor.lastrowid

    return availability_id


# Получаем свободное время
def get_availability(date=None):

    validate_date(date)

    with sqlite3.connect(DB_PATH) as connection:

        if date:
            cursor = connection.execute("""
                SELECT * FROM availability
                WHERE date = ?
                ORDER BY start_time
            """, (date,))
        else:
            cursor = connection.execute("""
                SELECT * FROM availability
                ORDER BY date, start_time
            """)

        availability = cursor.fetchall()

    return availability


if __name__ == "__main__":
    create_database()