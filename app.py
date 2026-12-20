import os
from datetime import date

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from src.main import run_agent, manage_agent_state

from src.database import (
    create_database,
    get_tasks,
    get_schedule,
    get_progress,
    check_free_time
)

# НАСТРОЙКИ СТРАНИЦЫ

st.set_page_config(
    page_title="AI Smart Personal Planner",
    page_icon="📅",
    layout="wide"
)


# ЗАГРУЗКА API-КЛЮЧА

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key or api_key == "your_api_key_here":
    st.error("Please add your OpenAI API key to the .env file.")
    st.stop()


# Создаём подключение к OpenAI
@st.cache_resource
def get_client(key):
    return OpenAI(api_key=key)


client = get_client(api_key)


# ПОДКЛЮЧЕНИЕ БАЗЫ ДАННЫХ

if "database_ready" not in st.session_state:
    create_database()
    st.session_state.database_ready = True


# СОСТОЯНИЕ АГЕНТА И ИСТОРИЯ ЧАТА

if "agent_state" not in st.session_state:
    st.session_state.agent_state = manage_agent_state()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ВЫБОР ЯЗЫКА

language = st.selectbox(
    "Language / Язык / Тіл",
    ["Русский", "Қазақша", "English"],
    key="selected_language"
)


# ПЕРЕВОДЫ ИНТЕРФЕЙСА

TRANSLATIONS = {

    # РУССКИЙ
    "Русский": {

        "subtitle": "Ваш персональный AI-помощник",
        "total": "Всего задач",
        "completed": "Выполнено",
        "progress": "Прогресс",
        "chat": "AI-помощник",
        "tasks": "Мои задачи",
        "schedule": "Моё расписание",
        "free": "Свободное время",

        "date": "Выберите дату",
        "send": "Напишите сообщение...",
        "welcome": "Здравствуйте! Я ваш AI-помощник. Чем могу помочь?",

        "confirm": "Подтвердить действие?",
        "yes": "Да, подтвердить",
        "no": "Нет, отменить",

        "empty": "Пока нет сохранённых задач.",
        "no_free": "Нет свободного времени.",
        "no_schedule": "Расписание пока пустое.",

        "task": "Задача",
        "category": "Категория",
        "deadline": "Срок",
        "priority": "Приоритет",
        "duration": "Длительность",
        "status": "Статус",
        "scheduled": "Запланировано",

        "date_column": "Дата",
        "time_column": "Время",

        "hours": "часов",
        "minutes": "минут",
        "minutes_short": "мин",

        "waiting": "AI думает...",

        "low": "Низкий",
        "medium": "Средний",
        "high": "Высокий",

        "pending_status": "Ожидает выполнения",
        "completed_status": "Выполнено",

        "footer": "AI Smart Personal Planner | Python, SQLite, Streamlit и OpenAI"
    },


    # КАЗАХСКИЙ
    "Қазақша": {

        "subtitle": "Сіздің жеке AI-көмекшіңіз",
        "total": "Барлық тапсырма",
        "completed": "Орындалды",
        "progress": "Орындалу барысы",
        "chat": "AI-көмекші",
        "tasks": "Менің тапсырмаларым",
        "schedule": "Менің кестем",
        "free": "Бос уақыт",

        "date": "Күнді таңдаңыз",
        "send": "Хабарламаңызды жазыңыз...",
        "welcome": "Сәлеметсіз бе! Мен сіздің AI-көмекшіңізбін. Қалай көмектесе аламын?",

        "confirm": "Осы әрекетті растайсыз ба?",
        "yes": "Иә, растау",
        "no": "Жоқ, бас тарту",

        "empty": "Әзірге сақталған тапсырмалар жоқ.",
        "no_free": "Бос уақыт жоқ.",
        "no_schedule": "Әзірге кесте бос.",

        "task": "Тапсырма",
        "category": "Санат",
        "deadline": "Мерзімі",
        "priority": "Басымдық",
        "duration": "Ұзақтығы",
        "status": "Күйі",
        "scheduled": "Жоспарланған уақыт",

        "date_column": "Күні",
        "time_column": "Уақыты",

        "hours": "сағат",
        "minutes": "минут",
        "minutes_short": "мин",

        "waiting": "AI жауап дайындауда...",

        "low": "Төмен",
        "medium": "Орташа",
        "high": "Жоғары",

        "pending_status": "Күтілуде",
        "completed_status": "Орындалды",

        "footer": "AI Smart Personal Planner | Python, SQLite, Streamlit және OpenAI"
    },


    # АНГЛИЙСКИЙ
    "English": {

        "subtitle": "Your personal AI assistant",
        "total": "Total tasks",
        "completed": "Completed",
        "progress": "Progress",
        "chat": "AI Assistant",
        "tasks": "My Tasks",
        "schedule": "My Schedule",
        "free": "Free Time",

        "date": "Select date",
        "send": "Write your message...",
        "welcome": "Hello! I am your AI assistant. How can I help?",

        "confirm": "Confirm this action?",
        "yes": "Yes, confirm",
        "no": "No, cancel",

        "empty": "No saved tasks yet.",
        "no_free": "No free time available.",
        "no_schedule": "No saved schedule yet.",

        "task": "Task",
        "category": "Category",
        "deadline": "Deadline",
        "priority": "Priority",
        "duration": "Duration",
        "status": "Status",
        "scheduled": "Scheduled",

        "date_column": "Date",
        "time_column": "Time",

        "hours": "hours",
        "minutes": "minutes",
        "minutes_short": "min",

        "waiting": "AI is thinking...",

        "low": "Low",
        "medium": "Medium",
        "high": "High",

        "pending_status": "Pending",
        "completed_status": "Completed",

        "footer": "AI Smart Personal Planner | Python, SQLite, Streamlit and OpenAI"
    }
}


# Выбираем переводы текущего языка
T = TRANSLATIONS[language]


# ПЕРЕВОД ОТВЕТОВ AI-АГЕНТА

FIXED_MESSAGES = {

    "Plan cancelled. No changes were saved.": {
        "Русский": "План отменён. Изменения не сохранены.",
        "Қазақша": "Жоспардан бас тартылды. Өзгерістер сақталған жоқ.",
        "English": "Plan cancelled. No changes were saved."
    },

    "Task added successfully.": {
        "Русский": "Задача успешно добавлена.",
        "Қазақша": "Тапсырма сәтті қосылды.",
        "English": "Task added successfully."
    },

    "Task completed successfully.": {
        "Русский": "Задача успешно выполнена.",
        "Қазақша": "Тапсырма сәтті орындалды.",
        "English": "Task completed successfully."
    },

    "Priority updated successfully.": {
        "Русский": "Приоритет успешно изменён.",
        "Қазақша": "Басымдық сәтті өзгертілді.",
        "English": "Priority updated successfully."
    },

    "Task deadline updated successfully.": {
        "Русский": "Срок задачи успешно изменён.",
        "Қазақша": "Тапсырманың мерзімі сәтті өзгертілді.",
        "English": "Task deadline updated successfully."
    }
}


# Переводим стандартные сообщения
def translate_agent_message(message):

    translations = FIXED_MESSAGES.get(message)

    if translations:
        return translations[language]

    return message


# ОФОРМЛЕНИЕ СТРАНИЦЫ

st.markdown("""
<style>

    .stApp {
        background-color: #F5F7FB;
    }

    .main-title {
        color: #203C68;
        font-size: 32px;
        font-weight: 750;
    }

    .subtitle {
        color: #718096;
        font-size: 15px;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 18px;
        border-radius: 14px;
        border: 1px solid #E5EAF2;
    }

    div[data-testid="stChatMessage"] {
        border-radius: 14px;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

</style>
""", unsafe_allow_html=True)


# ЗАГОЛОВОК

st.markdown(
    '<div class="main-title">📅 AI Smart Personal Planner</div>',
    unsafe_allow_html=True
)

st.markdown(
    f'<div class="subtitle">{T["subtitle"]}</div>',
    unsafe_allow_html=True
)

st.divider()


# ПОЛУЧАЕМ ДАННЫЕ ИЗ БАЗЫ

tasks = get_tasks()
schedule = get_schedule()
progress = get_progress()


# ПОКАЗАТЕЛИ ПРОГРЕССА

st.subheader("📊 " + T["progress"])

c1, c2, c3 = st.columns(3)

with c1:
    st.metric(
        T["total"],
        progress["total_tasks"]
    )

with c2:
    st.metric(
        T["completed"],
        progress["completed_tasks"]
    )

with c3:
    st.metric(
        T["progress"],
        f'{progress["completion_rate"]}%'
    )

st.progress(
    progress["completion_rate"] / 100
)


# ЧАТ С AI

st.divider()
st.subheader("💬 " + T["chat"])

with st.container(border=True):

    if not st.session_state.chat_history:
        st.info(T["welcome"])

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])


# ПОДТВЕРЖДЕНИЕ ДЕЙСТВИЯ

agent_state = st.session_state.agent_state

if agent_state.get("pending_plan") is not None:

    st.warning(T["confirm"])

    col_yes, col_no = st.columns(2)

    # Подтверждаем действие
    with col_yes:

        if st.button(
            "✅ " + T["yes"],
            type="primary",
            width="stretch"
        ):

            # Передаём подтверждение и выбранный язык
            answer = run_agent(
                client,
                "yes",
                st.session_state.agent_state,
                language=language
            )

            answer = translate_agent_message(answer)

            st.session_state.chat_history.extend([
                {
                    "role": "user",
                    "content": T["yes"]
                },
                {
                    "role": "assistant",
                    "content": answer
                }
            ])

            st.rerun()

    # Отменяем действие
    with col_no:

        if st.button(
            "❌ " + T["no"],
            width="stretch"
        ):

            # Передаём отмену и выбранный язык
            answer = run_agent(
                client,
                "no",
                agent_state,
                language=language
            )

            answer = translate_agent_message(answer)

            st.session_state.chat_history.extend([
                {
                    "role": "user",
                    "content": T["no"]
                },
                {
                    "role": "assistant",
                    "content": answer
                }
            ])

            st.rerun()


# ВВОД СООБЩЕНИЯ

prompt = st.chat_input(
    T["send"],
    disabled=agent_state.get("pending_plan") is not None
)

if prompt:

    # Сохраняем сообщение пользователя
    st.session_state.chat_history.append({
        "role": "user",
        "content": prompt
    })

    # Отправляем запрос AI-агенту
    with st.spinner(T["waiting"]):

        # Отправляем сообщение AI на выбранном языке
        answer = run_agent(
            client,
            prompt,
            st.session_state.agent_state,
            language=language
        )

    answer = translate_agent_message(answer)

    # Сохраняем ответ AI
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()


# ТАБЛИЦА ЗАДАЧ

st.divider()
st.subheader("📋 " + T["tasks"])

if tasks:

    task_rows = []

    for task in tasks:

        task_id = task[0]

        # Находим расписание задачи
        task_schedule = [
            item for item in schedule
            if item[1] == task_id
        ]

        scheduled_text = "; ".join(
            f"{item[2]} {item[3]}–{item[4]}"
            for item in task_schedule
        )

        # Переводим приоритет
        priority = {
            "low": T["low"],
            "medium": T["medium"],
            "high": T["high"]
        }.get(str(task[4]).lower(), task[4])

        # Переводим статус
        status = {
            "pending": T["pending_status"],
            "completed": T["completed_status"]
        }.get(str(task[6]).lower(), task[6])

        task_rows.append({

            "ID": task_id,

            T["task"]: task[1],

            T["category"]: task[2],

            T["deadline"]: task[3] or "-",

            T["priority"]: priority,

            T["duration"]: f'{task[5]} {T["minutes_short"]}',

            T["status"]: status,

            T["scheduled"]: scheduled_text or "-"
        })

    st.dataframe(
        task_rows,
        width="stretch",
        hide_index=True
    )

else:

    st.info(T["empty"])


# ТАБЛИЦА РАСПИСАНИЯ

st.divider()
st.subheader("📅 " + T["schedule"])

if schedule:

    # Создаём словарь названий задач
    task_names = {
        task[0]: task[1]
        for task in tasks
    }

    schedule_rows = []

    for item in schedule:

        schedule_rows.append({

            T["task"]: task_names.get(
                item[1],
                f"Task #{item[1]}"
            ),

            T["date_column"]: item[2],

            T["time_column"]: f"{item[3]} – {item[4]}"
        })

    st.dataframe(
        schedule_rows,
        width="stretch",
        hide_index=True
    )

else:

    st.info(T["no_schedule"])


# СВОБОДНОЕ ВРЕМЯ

st.divider()
st.subheader("⏰ " + T["free"])

selected_date = st.date_input(
    T["date"],
    value=date.today()
)

try:

    # Проверяем свободное время в базе
    free_info = check_free_time(
        selected_date.isoformat()
    )

    total_minutes = free_info["total_free_minutes"]

    hours = total_minutes // 60
    minutes = total_minutes % 60

    st.metric(
        T["free"],
        f"{hours} {T['hours']} {minutes} {T['minutes']}"
    )

    # Показываем свободные интервалы
    if free_info["free_intervals"]:

        for interval in free_info["free_intervals"]:

            st.success(
                f'{interval["start_time"]} – '
                f'{interval["end_time"]} '
                f'({interval["duration_minutes"]} {T["minutes_short"]})'
            )

    else:

        st.info(T["no_free"])


except ValueError as error:

    st.error(str(error))


# НИЖНЯЯ ЧАСТЬ СТРАНИЦЫ

st.divider()

st.caption(T["footer"])