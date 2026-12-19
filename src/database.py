import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

# Путь к базе данных
DB_PATH = Path(__file__).resolve().parent.parent / ".private" / "planner.db"

# Максимальный период планирования
MAX_PLANNING_DAYS = 31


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

        # Таблица расписания
        connection.execute("""
            CREATE TABLE IF NOT EXISTS schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                FOREIGN KEY (task_id) REFERENCES tasks(id)
            )
        """)

        # Таблица занятого времени пользователя
        connection.execute("""
            CREATE TABLE IF NOT EXISTS busy_time (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL
            )
        """)

    print("Database created successfully!")

# Проверяем формат даты
def validate_date(date, required=False):

    if date is None and not required:
        return

    if not isinstance(date, str):
        raise ValueError("Date must be in YYYY-MM-DD format.")

    try:
        parsed = datetime.strptime(date, "%Y-%m-%d")

        if parsed.date().isoformat() != date:
            raise ValueError

    except ValueError:
        raise ValueError("Date must be in YYYY-MM-DD format.")


# Проверяем формат времени
def validate_time(time):

    if not isinstance(time, str):
        raise ValueError("Time must be in HH:MM format.")

    try:
        parsed = datetime.strptime(time, "%H:%M")

        if parsed.strftime("%H:%M") != time:
            raise ValueError

    except ValueError:
        raise ValueError("Time must be in HH:MM format.")

    return parsed


# Проверяем идентификатор задачи
def validate_task_id(task_id):

    if type(task_id) is not int or task_id <= 0:
        raise ValueError("Task ID must be a positive integer.")


# Проверяем временной интервал
def validate_time_interval(start_time, end_time):

    start = validate_time(start_time)
    end = validate_time(end_time)

    if end <= start:
        raise ValueError("End time must be later than start time.")

    return start, end


# Добавляем новую задачу
def add_task(title, category, deadline, priority, duration_minutes):

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Task title cannot be empty.")
    
    if category is not None and not isinstance(category, str):
        raise ValueError("Category must be a string or None.")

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

    validate_task_id(task_id)

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            UPDATE tasks
            SET status = 'completed'
            WHERE id = ?
        """, (task_id,))

    return cursor.rowcount > 0


# Изменяем приоритет задачи
def update_priority(task_id, new_priority):

    validate_task_id(task_id)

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

    validate_task_id(task_id)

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

    validate_task_id(task_id)

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute("""
            DELETE FROM tasks
            WHERE id = ?
        """, (task_id,))

    return cursor.rowcount > 0


# Сохраняем свободный временной интервал
def add_availability(date, start_time, end_time):

    # Проверяем дату и временной интервал
    validate_date(date, required=True)
    validate_time_interval(start_time, end_time)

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

# Получаем сохраненное расписание
def get_schedule(date=None):

    validate_date(date)

    with sqlite3.connect(DB_PATH) as connection:

        if date:
            cursor = connection.execute("""
                SELECT * FROM schedule
                WHERE date = ?
                ORDER BY start_time
            """, (date,))
        else:
            cursor = connection.execute("""
                SELECT * FROM schedule
                ORDER BY date, start_time
            """)

        schedule = cursor.fetchall()

    return schedule

# Проверяем свободное время на определенную дату
def check_free_time(date):

    if not date:
        raise ValueError("Date is required.")

    validate_date(date)

    availability = get_availability(date)
    schedule = get_schedule(date)

    # Переводим время в минуты
    def to_minutes(time):
        value = datetime.strptime(time, "%H:%M")
        return value.hour * 60 + value.minute

    # Переводим минуты обратно во время
    def to_time(minutes):
        return f"{minutes // 60:02d}:{minutes % 60:02d}"

    # Получаем доступные интервалы
    available = sorted(
        (to_minutes(row[2]), to_minutes(row[3]))
        for row in availability
    )

    # Объединяем пересекающиеся интервалы
    merged = []

    for start, end in available:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])

    # Получаем дополнительные занятые интервалы
    with sqlite3.connect(DB_PATH) as connection:
        busy_time = connection.execute("""
            SELECT start_time, end_time
            FROM busy_time
            WHERE date = ?
        """, (date,)).fetchall()

    # Объединяем расписание и занятое время
    busy = sorted(
        [
            (to_minutes(row[3]), to_minutes(row[4]))
            for row in schedule
        ] + [
            (to_minutes(row[0]), to_minutes(row[1]))
            for row in busy_time
        ]
    )

    free_intervals = []

    # Исключаем занятое время
    for start, end in merged:

        current = start

        for busy_start, busy_end in busy:

            if busy_end <= current:
                continue

            if busy_start >= end:
                break

            if busy_start > current:
                free_intervals.append(
                    (current, busy_start)
                )

            current = max(current, busy_end)

            if current >= end:
                break

        if current < end:
            free_intervals.append((current, end))

    # Формируем результат
    intervals = [
        {
            "start_time": to_time(start),
            "end_time": to_time(end),
            "duration_minutes": end - start
        }
        for start, end in free_intervals
    ]

    return {
        "date": date,
        "free_intervals": intervals,
        "total_free_minutes": sum(
            end - start
            for start, end in free_intervals
        )
    }

# Создаем план на выбранный период
def create_plan(start_date, end_date):

    if not start_date or not end_date:
        raise ValueError("Start and end dates are required.")

    validate_date(start_date)
    validate_date(end_date)

    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    if end < start:
        raise ValueError("End date cannot be before start date.")

    # Ограничиваем период планирования
    if (end - start).days + 1 > MAX_PLANNING_DAYS:
        raise ValueError("Planning period cannot exceed 31 days.")

    # Получаем невыполненные задачи
    tasks = [
        task for task in get_tasks()
        if task[6] == "pending"
    ]

    # Определяем порядок приоритетов
    priorities = {
        "high": 0,
        "medium": 1,
        "low": 2
    }

    # Сортируем по дедлайну, затем по приоритету
    tasks.sort(
        key=lambda task: (
            task[3] or "9999-12-31",
            priorities[task[4]]
        )
    )

    # Переводим время в минуты
    def to_minutes(time):
        value = datetime.strptime(time, "%H:%M")
        return value.hour * 60 + value.minute

    # Переводим минуты обратно во время
    def to_time(minutes):
        return f"{minutes // 60:02d}:{minutes % 60:02d}"

    plan = []
    unscheduled_tasks = []

    # Получаем уже запланированное время
    scheduled_minutes = {}

    for row in get_schedule():
        task_id = row[1]
        duration = to_minutes(row[4]) - to_minutes(row[3])

        scheduled_minutes[task_id] = (
            scheduled_minutes.get(task_id, 0) + duration
        )

    # Получаем свободные интервалы на каждый день
    free_slots = []
    current_date = start

    while current_date <= end:

        date = current_date.strftime("%Y-%m-%d")
        result = check_free_time(date)

        for interval in result["free_intervals"]:
            free_slots.append({
                "date": date,
                "start": to_minutes(interval["start_time"]),
                "end": to_minutes(interval["end_time"])
            })

        if current_date == end:
            break

        current_date += timedelta(days=1)

    # Распределяем задачи по свободным интервалам
    for task in tasks:

        task_id = task[0]
        title = task[1]
        deadline = task[3]

        remaining = max(
            0,
            task[5] - scheduled_minutes.get(task_id, 0)
        )

        for slot in free_slots:

            if remaining == 0:
                break

            # Не планируем задачи после дедлайна
            if deadline and slot["date"] > deadline:
                continue

            available = slot["end"] - slot["start"]

            if available <= 0:
                continue

            duration = min(remaining, available)

            task_start = slot["start"]
            task_end = task_start + duration

            plan.append({
                "task_id": task_id,
                "title": title,
                "date": slot["date"],
                "start_time": to_time(task_start),
                "end_time": to_time(task_end),
                "duration_minutes": duration
            })

            slot["start"] = task_end
            remaining -= duration

        # Сохраняем информацию о нехватке времени
        if remaining > 0:
            unscheduled_tasks.append({
                "task_id": task_id,
                "title": title,
                "remaining_minutes": remaining
            })

    # Сортируем готовый план по дате и времени
    plan.sort(
        key=lambda item: (
            item["date"],
            item["start_time"]
        )
    )

    return {
        "start_date": start_date,
        "end_date": end_date,
        "plan": plan,
        "unscheduled_tasks": unscheduled_tasks,
        "total_planned_minutes": sum(
            item["duration_minutes"]
            for item in plan
        )
    }

# Сохраняем подтвержденное расписание
def save_plan(plan):

    if not isinstance(plan, list) or not plan:
        raise ValueError("Plan must be a non-empty list.")

    with sqlite3.connect(DB_PATH) as connection:

        # Включаем проверку связей между таблицами
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")

        saved_count = 0

        for item in plan:

            # Проверяем структуру элемента расписания
            required_fields = {
                "task_id", "date", "start_time", "end_time"
            }

            if not isinstance(item, dict):
                raise ValueError("Invalid schedule item.")

            if not required_fields.issubset(item):
                raise ValueError("Missing schedule fields.")

            task_id = item["task_id"]
            date = item["date"]
            start_time = item["start_time"]
            end_time = item["end_time"]

            # Проверяем ID, дату и время
            validate_task_id(task_id)
            validate_date(date, required=True)

            start, end = validate_time_interval(
                start_time, end_time
            )

            # Проверяем существование и статус задачи
            task = connection.execute("""
                SELECT deadline, status, duration_minutes
                FROM tasks
                WHERE id = ?
            """, (task_id,)).fetchone()

            if task is None:
                raise ValueError("Task not found.")

            if task[1] != "pending":
                raise ValueError("Task is already completed.")

            # Проверяем дедлайн
            if task[0] and date > task[0]:
                raise ValueError("Task cannot be scheduled after its deadline.")

            # Проверяем доступность пользователя
            availability = connection.execute("""
                SELECT start_time, end_time
                FROM availability
                WHERE date = ?
                ORDER BY start_time
            """, (date,)).fetchall()

            current = start

            for available_start, available_end in availability:

                a_start = datetime.strptime(available_start, "%H:%M")
                a_end = datetime.strptime(available_end, "%H:%M")

                if a_start <= current < a_end:
                    current = a_end

                if current >= end:
                    break

            if current < end:
                raise ValueError("Time is outside user availability.")

            # Проверяем пересечение с другими задачами
            conflict = connection.execute("""
                SELECT id FROM schedule
                WHERE date = ?
                AND start_time < ?
                AND end_time > ?
            """, (date, end_time, start_time)).fetchone()

            if conflict:
                raise ValueError("Schedule conflict detected.")

            # Проверяем дополнительное занятое время
            busy_conflict = connection.execute("""
                SELECT id FROM busy_time
                WHERE date = ?
                AND start_time < ?
                AND end_time > ?
            """, (date, end_time, start_time)).fetchone()

            if busy_conflict:
                raise ValueError("Busy time conflict detected.")

            # Проверяем общую продолжительность задачи
            existing = connection.execute("""
                SELECT start_time, end_time
                FROM schedule
                WHERE task_id = ?
            """, (task_id,)).fetchall()

            scheduled_minutes = 0

            for old_start, old_end in existing:
                difference = (
                    datetime.strptime(old_end, "%H:%M")
                    - datetime.strptime(old_start, "%H:%M")
                )
                scheduled_minutes += int(
                    difference.total_seconds() / 60
                )

            duration = int((end - start).total_seconds() / 60)

            if scheduled_minutes + duration > task[2]:
                raise ValueError("Task duration exceeded.")

            # Сохраняем задачу в расписание
            connection.execute("""
                INSERT INTO schedule
                (task_id, date, start_time, end_time)
                VALUES (?, ?, ?, ?)
            """, (task_id, date, start_time, end_time))

            saved_count += 1

    return {
        "saved_count": saved_count,
        "message": "Plan saved successfully."
    }

# Проверяем возможность переноса задачи на выбранное время
def move_task(task_id, new_date, new_start_time, new_end_time):

    # Проверяем ID, дату и время
    validate_task_id(task_id)
    validate_date(new_date, required=True)

    # Проверяем, что дата не прошла
    today = datetime.now().date().isoformat()

    if new_date < today:
        raise ValueError("Cannot move a task to a past date.")

    start, end = validate_time_interval(
        new_start_time, new_end_time
    )

    # Получаем информацию о задаче
    with sqlite3.connect(DB_PATH) as connection:

        task = connection.execute("""
            SELECT deadline, status, duration_minutes
            FROM tasks
            WHERE id = ?
        """, (task_id,)).fetchone()

        if task is None:
            raise ValueError("Task not found.")

        if task[1] != "pending":
            raise ValueError("Task is already completed.")

        # Проверяем дедлайн
        if task[0] and new_date > task[0]:
            raise ValueError(
                "Task cannot be scheduled after its deadline."
            )

        # Получаем старое расписание
        old_schedule = connection.execute("""
            SELECT id, task_id, date, start_time, end_time
            FROM schedule
            WHERE task_id = ?
            ORDER BY date, start_time
        """, (task_id,)).fetchall()

        if len(old_schedule) != 1:
            raise ValueError(
                "Task must have exactly one scheduled time block to move."
            )

        old = old_schedule[0]

        # Проверяем продолжительность
        old_duration = (
            datetime.strptime(old[4], "%H:%M")
            - datetime.strptime(old[3], "%H:%M")
        ).total_seconds() / 60

        new_duration = (
            end - start
        ).total_seconds() / 60

        if old_duration != new_duration:
            raise ValueError(
                "New time must have the same duration as the current schedule."
            )

        # Проверяем доступность пользователя
        availability = connection.execute("""
            SELECT start_time, end_time
            FROM availability
            WHERE date = ?
            ORDER BY start_time
        """, (new_date,)).fetchall()

        current = start

        for available_start, available_end in availability:

            a_start = datetime.strptime(
                available_start, "%H:%M"
            )
            a_end = datetime.strptime(
                available_end, "%H:%M"
            )

            if a_start <= current < a_end:
                current = a_end

            if current >= end:
                break

        if current < end:
            raise ValueError("Time is outside user availability.")

        # Проверяем конфликты с другими задачами
        conflict = connection.execute("""
            SELECT id FROM schedule
            WHERE date = ?
            AND start_time < ?
            AND end_time > ?
            AND id != ?
        """, (
            new_date,
            new_end_time,
            new_start_time,
            old[0]
        )).fetchone()

        if conflict:
            raise ValueError("Schedule conflict detected.")

        # Проверяем занятое время
        busy_conflict = connection.execute("""
            SELECT id FROM busy_time
            WHERE date = ?
            AND start_time < ?
            AND end_time > ?
        """, (
            new_date,
            new_end_time,
            new_start_time
        )).fetchone()

        if busy_conflict:
            raise ValueError("Busy time conflict detected.")

        # Возвращаем предложение без изменения базы данных
        return {
            "type": "move_task",
            "task_id": task_id,
            "old_schedule": old,
            "new_schedule": {
                "date": new_date,
                "start_time": new_start_time,
                "end_time": new_end_time
            }
        }


def save_moved_task(proposal):
    """Сохраняет подтвержденный перенос задачи."""

    # Проверяем предложение
    if not isinstance(proposal, dict):
        raise ValueError("Invalid move proposal.")

    task_id = proposal["task_id"]
    old = proposal["old_schedule"]
    new = proposal["new_schedule"]

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("BEGIN IMMEDIATE")

        # Проверяем, не изменилось ли старое расписание
        current = connection.execute("""
            SELECT id, task_id, date, start_time, end_time
            FROM schedule
            WHERE id = ? AND task_id = ?
        """, (old[0], task_id)).fetchone()

        if current != tuple(old):
            raise ValueError("Schedule has changed. Try again.")

        # Повторно проверяем задачу и дедлайн
        task = connection.execute("""
            SELECT deadline, status
            FROM tasks
            WHERE id = ?
        """, (task_id,)).fetchone()

        if task is None or task[1] != "pending":
            raise ValueError("Task is not available.")

        if task[0] and new["date"] > task[0]:
            raise ValueError("New date exceeds the deadline.")

        # Проверяем новое время
        validate_date(new["date"], required=True)

        # Проверяем, что новая дата не прошла
        today = datetime.now().date().isoformat()

        if new["date"] < today:
            raise ValueError("Cannot move a task to a past date.")

        start, end = validate_time_interval(
            new["start_time"], new["end_time"]
        )

        old_duration = (
            datetime.strptime(old[4], "%H:%M")
            - datetime.strptime(old[3], "%H:%M")
        ).total_seconds()

        new_duration = (end - start).total_seconds()

        if old_duration != new_duration:
            raise ValueError("Task duration cannot be changed.")

        # Проверяем доступность пользователя
        availability = connection.execute("""
            SELECT start_time, end_time
            FROM availability
            WHERE date = ?
            ORDER BY start_time
        """, (new["date"],)).fetchall()

        current_time = start

        for a, b in availability:
            a = datetime.strptime(a, "%H:%M")
            b = datetime.strptime(b, "%H:%M")

            if a <= current_time < b:
                current_time = b

            if current_time >= end:
                break

        if current_time < end:
            raise ValueError("Time is outside user availability.")

        # Проверяем другие задачи
        conflict = connection.execute("""
            SELECT id FROM schedule
            WHERE date = ?
            AND start_time < ?
            AND end_time > ?
            AND id != ?
        """, (
            new["date"],
            new["end_time"],
            new["start_time"],
            old[0]
        )).fetchone()

        if conflict:
            raise ValueError("Schedule conflict detected.")

        # Проверяем занятое время
        busy = connection.execute("""
            SELECT id FROM busy_time
            WHERE date = ?
            AND start_time < ?
            AND end_time > ?
        """, (
            new["date"],
            new["end_time"],
            new["start_time"]
        )).fetchone()

        if busy:
            raise ValueError("Busy time conflict detected.")

        # Обновляем существующую запись
        connection.execute("""
            UPDATE schedule
            SET date = ?, start_time = ?, end_time = ?
            WHERE id = ?
        """, (
            new["date"],
            new["start_time"],
            new["end_time"],
            old[0]
        ))

    return {
        "saved_count": 1,
        "message": "Task moved successfully."
    }


# Получаем прогресс пользователя
def get_progress():

    tasks = get_tasks()

    # Разделяем выполненные и невыполненные задачи
    completed = [
        task for task in tasks
        if task[6] == "completed"
    ]

    pending = [
        task for task in tasks
        if task[6] == "pending"
    ]

    total_tasks = len(tasks)
    completed_tasks = len(completed)
    pending_tasks = len(pending)

    # Рассчитываем процент выполнения
    completion_rate = (
        round(completed_tasks / total_tasks * 100, 2)
        if total_tasks > 0 else 0
    )

    # Рассчитываем продолжительность задач
    completed_minutes = sum(
        task[5] for task in completed
    )

    pending_minutes = sum(
        task[5] for task in pending
    )

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "completion_rate": completion_rate,
        "completed_minutes": completed_minutes,
        "pending_minutes": pending_minutes
    }

# Предлагаем новое расписание при возникновении конфликта
def reschedule_tasks(date, start_time, end_time, end_date):

    # Проверяем даты
    if not date or not end_date:
        raise ValueError("Dates are required.")

    validate_date(date)
    validate_date(end_date)

    if end_date < date:
        raise ValueError("End date cannot be before conflict date.")
    
    # Ограничиваем период переноса расписания
    period = (
        datetime.strptime(end_date, "%Y-%m-%d")
        - datetime.strptime(date, "%Y-%m-%d")
    ).days + 1

    if period > MAX_PLANNING_DAYS:
        raise ValueError("Planning period cannot exceed 31 days.")

    # Переводим время в минуты
    def to_minutes(time):
        value = datetime.strptime(time, "%H:%M")
        return value.hour * 60 + value.minute

    def to_time(minutes):
        return f"{minutes // 60:02d}:{minutes % 60:02d}"

    # Проверяем новый занятый интервал
    validate_time_interval(start_time, end_time)

    busy_start = to_minutes(start_time)
    busy_end = to_minutes(end_time)

    # Получаем задачи и расписание
    tasks = {
        task[0]: task
        for task in get_tasks()
    }

    schedule = get_schedule()

    # Находим конфликтующие задачи
    conflicts = []

    for row in schedule:

        if row[2] != date:
            continue

        if (
            to_minutes(row[3]) < busy_end
            and to_minutes(row[4]) > busy_start
        ):
            conflicts.append(row)

    # Получаем свободные интервалы
    free_slots = []

    current_date = datetime.strptime(date, "%Y-%m-%d")
    last_date = datetime.strptime(end_date, "%Y-%m-%d")

    while current_date <= last_date:

        day = current_date.strftime("%Y-%m-%d")
        result = check_free_time(day)

        for interval in result["free_intervals"]:

            start = to_minutes(interval["start_time"])
            end = to_minutes(interval["end_time"])

            # Исключаем новый занятый интервал
            if day == date and start < busy_end and end > busy_start:

                if start < busy_start:
                    free_slots.append({
                        "date": day,
                        "start": start,
                        "end": busy_start
                    })

                if end > busy_end:
                    free_slots.append({
                        "date": day,
                        "start": busy_end,
                        "end": end
                    })

            else:
                free_slots.append({
                    "date": day,
                    "start": start,
                    "end": end
                })

        if current_date == last_date:
            break

        current_date += timedelta(days=1)

    # Сортируем задачи по дедлайну и приоритету
    priorities = {
        "high": 0,
        "medium": 1,
        "low": 2
    }

    conflicts.sort(
        key=lambda row: (
            tasks[row[1]][3] or "9999-12-31",
            priorities[tasks[row[1]][4]]
        )
    )

    plan = []
    unscheduled_tasks = []

    # Ищем новое время для конфликтующих задач
    for row in conflicts:

        task = tasks[row[1]]

        remaining = (
            to_minutes(row[4]) - to_minutes(row[3])
        )

        if task[6] != "pending":
            raise ValueError("Cannot reschedule a completed task.")

        for slot in free_slots:

            if remaining == 0:
                break

            # Учитываем дедлайн
            if task[3] and slot["date"] > task[3]:
                continue

            available = slot["end"] - slot["start"]

            if available <= 0:
                continue

            duration = min(remaining, available)

            new_start = slot["start"]
            new_end = new_start + duration

            plan.append({
                "task_id": task[0],
                "title": task[1],
                "date": slot["date"],
                "start_time": to_time(new_start),
                "end_time": to_time(new_end),
                "duration_minutes": duration
            })

            slot["start"] = new_end
            remaining -= duration

        # Проверяем, хватило ли времени
        if remaining > 0:

            unscheduled_tasks.append({
                "task_id": task[0],
                "title": task[1],
                "remaining_minutes": remaining
            })

    plan.sort(
        key=lambda item: (
            item["date"],
            item["start_time"]
        )
    )

    # Возвращаем предложение без изменения базы данных
    return {
        "type": "reschedule",
        "busy_time": {
            "date": date,
            "start_time": to_time(busy_start),
            "end_time": to_time(busy_end)
        },
        "conflicts": conflicts,
        "plan": plan,
        "unscheduled_tasks": unscheduled_tasks,
        "can_reschedule": len(unscheduled_tasks) == 0
    }

# Сохраняем подтвержденный перенос расписания
def save_rescheduled_plan(proposal):

    # Проверяем структуру предложения
    required_fields = {
        "can_reschedule", "busy_time", "conflicts", "plan"
    }

    if not isinstance(proposal, dict):
        raise ValueError("Invalid reschedule proposal.")

    if not required_fields.issubset(proposal):
        raise ValueError("Missing reschedule fields.")

    if proposal["can_reschedule"] is not True:
        raise ValueError("Not enough free time to reschedule tasks.")

    busy = proposal["busy_time"]
    conflicts = proposal["conflicts"]
    plan = proposal["plan"]

    # Проверяем структуру занятого времени
    if not isinstance(busy, dict):
        raise ValueError("Invalid busy time.")

    if not {"date", "start_time", "end_time"}.issubset(busy):
        raise ValueError("Missing busy time fields.")

    validate_date(busy["date"], required=True)
    validate_time_interval(busy["start_time"], busy["end_time"])

    # Проверяем списки расписания
    if not isinstance(conflicts, list) or not isinstance(plan, list):
        raise ValueError("Invalid reschedule data.")

    def to_minutes(time):
        value = validate_time(time)
        return value.hour * 60 + value.minute

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")

        # Повторно проверяем конфликтующие блоки
        current_conflicts = connection.execute("""
            SELECT * FROM schedule
            WHERE date = ?
            AND start_time < ?
            AND end_time > ?
            ORDER BY id
        """, (
            busy["date"],
            busy["end_time"],
            busy["start_time"]
        )).fetchall()

        expected_conflicts = sorted(
            tuple(row) for row in conflicts
        )

        if sorted(current_conflicts) != expected_conflicts:
            raise ValueError("Schedule has changed. Create a new proposal.")
        
        # Проверяем, не сохранен ли уже занятый интервал
        existing_busy = connection.execute("""
            SELECT id FROM busy_time
            WHERE date = ?
            AND start_time = ?
            AND end_time = ?
        """, (
            busy["date"],
            busy["start_time"],
            busy["end_time"]
        )).fetchone()

        if existing_busy:
            raise ValueError("Busy time is already saved.")

        # Проверяем сохранение продолжительности задач
        old_minutes = {}
        new_minutes = {}

        for row in conflicts:

            duration = (
                to_minutes(row[4]) - to_minutes(row[3])
            )

            old_minutes[row[1]] = (
                old_minutes.get(row[1], 0) + duration
            )

        for item in plan:

            # Проверяем структуру нового блока
            required_fields = {
                "task_id", "date", "start_time", "end_time"
            }

            if not isinstance(item, dict):
                raise ValueError("Invalid schedule item.")

            if not required_fields.issubset(item):
                raise ValueError("Missing schedule fields.")

            task_id = item["task_id"]

            validate_task_id(task_id)
            validate_date(item["date"], required=True)
            validate_time_interval(
                item["start_time"], item["end_time"]
            )

            duration = (
                to_minutes(item["end_time"])
                - to_minutes(item["start_time"])
            )

            if duration <= 0:
                raise ValueError("Invalid time interval.")

            new_minutes[task_id] = (
                new_minutes.get(task_id, 0) + duration
            )

        if old_minutes != new_minutes:
            raise ValueError("Task duration has changed.")

        # Удаляем старые конфликтующие блоки
        for row in conflicts:

            connection.execute("""
                DELETE FROM schedule WHERE id = ?
            """, (row[0],))

        # Сохраняем новое занятое время
        connection.execute("""
            INSERT INTO busy_time
            (date, start_time, end_time)
            VALUES (?, ?, ?)
        """, (
            busy["date"],
            busy["start_time"],
            busy["end_time"]
        ))

        # Проверяем и сохраняем новые блоки
        for item in plan:

            task_id = item["task_id"]
            date = item["date"]
            start_time = item["start_time"]
            end_time = item["end_time"]

            validate_date(date)

            start = to_minutes(start_time)
            end = to_minutes(end_time)

            task = connection.execute("""
                SELECT deadline, status, duration_minutes
                FROM tasks
                WHERE id = ?
            """, (task_id,)).fetchone()

            if task is None:
                raise ValueError("Task not found.")

            if task[1] != "pending":
                raise ValueError("Task is already completed.")

            if task[0] and date > task[0]:
                raise ValueError("Task cannot be scheduled after its deadline.")

            # Проверяем доступность пользователя
            availability = connection.execute("""
                SELECT start_time, end_time
                FROM availability
                WHERE date = ?
            """, (date,)).fetchall()

            intervals = sorted(
                (to_minutes(a), to_minutes(b))
                for a, b in availability
            )

            current = start

            for a_start, a_end in intervals:

                if a_start <= current < a_end:
                    current = a_end

                if current >= end:
                    break

            if current < end:
                raise ValueError("Time is outside user availability.")

            # Проверяем пересечение с расписанием
            conflict = connection.execute("""
                SELECT id FROM schedule
                WHERE date = ?
                AND start_time < ?
                AND end_time > ?
            """, (date, end_time, start_time)).fetchone()

            if conflict:
                raise ValueError("Schedule conflict detected.")

            # Проверяем занятое время
            busy_conflict = connection.execute("""
                SELECT id FROM busy_time
                WHERE date = ?
                AND start_time < ?
                AND end_time > ?
            """, (date, end_time, start_time)).fetchone()

            if busy_conflict:
                raise ValueError("Busy time conflict detected.")

            # Проверяем общую продолжительность задачи
            existing = connection.execute("""
                SELECT start_time, end_time
                FROM schedule
                WHERE task_id = ?
            """, (task_id,)).fetchall()

            scheduled_minutes = sum(
                to_minutes(b) - to_minutes(a)
                for a, b in existing
            )

            if scheduled_minutes + end - start > task[2]:
                raise ValueError("Task duration exceeded.")

            # Сохраняем новый блок
            connection.execute("""
                INSERT INTO schedule
                (task_id, date, start_time, end_time)
                VALUES (?, ?, ?, ?)
            """, (task_id, date, start_time, end_time))

    return {
        "removed_count": len(conflicts),
        "saved_count": len(plan),
        "message": "Schedule updated successfully."
    }

if __name__ == "__main__":
    create_database()