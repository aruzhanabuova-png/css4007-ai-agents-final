import os
import json
from dotenv import load_dotenv
from openai import OpenAI

from src.database import (
    create_database,
    save_plan,
    save_rescheduled_plan
)

from src.tools import TOOLS, execute_tool


# Модель и максимальное количество вызовов инструментов
MODEL = "gpt-6-luna"
MAX_STEPS = 5


# Основные инструкции для AI-агента
INSTRUCTIONS = """
You are an AI Smart Personal Planner.

Help users manage their tasks and create practical plans.
Use available tools when working with saved tasks.
Ask for missing information before creating or updating tasks.
Do not invent task IDs or database results.
Only confirm successful actions after receiving a successful tool result.

Remember the previous messages in the conversation.
Use previous context when answering follow-up questions.
Do not save a proposed schedule without user confirmation.

Use create_plan to generate a proposed schedule.
Never claim that an unconfirmed plan has been saved.
Use get_schedule to check saved schedules.
Ask the user for availability if it is missing.

Use reschedule_tasks when the user becomes unavailable
or reports a conflict with an existing schedule.

Ask for the conflict date, busy time and planning period
if this information is missing.

Do not invent busy time or available time.
If there is not enough free time, explain the problem
and suggest extending the planning period or adding availability.

Never save a rescheduled plan without user confirmation.
"""


# Создаем и обновляем состояние агента
def manage_agent_state(state=None, **updates):

    if state is None:
        state = {
            "messages": [],
            "pending_plan": None,
            "status": "idle",
            "goal": None,
            "steps": 0
        }

    state.update(updates)

    return state


# Выполняем план только после подтверждения пользователя
def execute_plan(state, confirmation):

    pending_plan = state["pending_plan"]

    # Проверяем наличие предложенного плана
    if not pending_plan:
        return {
            "success": False,
            "error": "No pending plan to save."
        }

    # Проверяем отмену плана
    if confirmation.strip().lower() in ["no", "cancel"]:

        manage_agent_state(
            state,
            pending_plan=None,
            status="cancelled"
        )

        return {
            "success": False,
            "message": "Plan cancelled. No changes were saved."
        }

    # Проверяем подтверждение
    if confirmation.strip().lower() not in ["yes", "confirm"]:

        return {
            "success": False,
            "error": "Please type 'yes' to save or 'no' to cancel."
        }

    try:

        # Определяем тип предложенного плана
        if (
            isinstance(pending_plan, dict)
            and pending_plan.get("type") == "reschedule"
        ):

            # Сохраняем перенос расписания
            result = save_rescheduled_plan(pending_plan)

        else:

            # Сохраняем обычное расписание
            result = save_plan(pending_plan)

        manage_agent_state(
            state,
            pending_plan=None,
            status="completed"
        )

        return {
            "success": True,
            "result": result
        }

    except ValueError as error:

        manage_agent_state(
            state,
            pending_plan=None,
            status="error"
        )

        return {
            "success": False,
            "error": str(error)
        }


# Обрабатываем запрос пользователя
def run_agent(client, user_request, state=None):

    # Проверяем, ожидает ли план подтверждения
    if state is not None and state["pending_plan"] is not None:

        result = execute_plan(state, user_request)

        if result["success"]:
            answer = result["result"]["message"]
        else:
            answer = result.get("message") or result["error"]

        # Сохраняем подтверждение и результат в истории
        state["messages"].extend([
            {"role": "user", "content": user_request},
            {"role": "assistant", "content": answer}
        ])

        return answer

    state = manage_agent_state(
        state,
        goal=user_request,
        status="running",
        steps=0
    )

    # Получаем историю предыдущих сообщений
    messages = list(state["messages"])

    # Добавляем новый запрос пользователя
    messages.append({
        "role": "user",
        "content": user_request
    })

    tool_count = 0

    while True:

        # Отправляем запрос модели
        response = client.responses.create(
            model=MODEL,
            instructions=INSTRUCTIONS,
            input=messages,
            tools=TOOLS,
            parallel_tool_calls=False
        )

        # Проверяем статус ответа
        if response.status != "completed":

            manage_agent_state(
                state,
                status="error"
            )

            return "Error: AI response was not completed."

        # Сохраняем ответ модели
        messages.extend(response.output)

        # Находим вызовы инструментов
        tool_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        # Завершаем выполнение запроса
        if not tool_calls:

            answer = response.output_text or "No final response."

            manage_agent_state(
                state,
                messages=messages,
                status="completed",
                steps=tool_count
            )

            return answer

        for tool_call in tool_calls:

            # Проверяем лимит вызовов
            if tool_count >= MAX_STEPS:

                manage_agent_state(
                    state,
                    status="step_limit",
                    steps=tool_count
                )

                return (
                    "Tool limit reached. "
                    "Please check saved tasks before retrying."
                )

            tool_count += 1

            manage_agent_state(
                state,
                steps=tool_count
            )

            print(f"\nTool selected: {tool_call.name}")

            try:

                # Преобразуем JSON в словарь Python
                arguments = json.loads(tool_call.arguments)

                # Выполняем инструмент
                result = execute_tool(
                    tool_call.name,
                    arguments
                )

            except json.JSONDecodeError:

                result = {
                    "success": False,
                    "error": "Invalid JSON arguments."
                }

            print(f"Tool result: {result}")

            # Передаем результат обратно модели
            messages.append({
                "type": "function_call_output",
                "call_id": tool_call.call_id,
                "output": json.dumps(
                    result,
                    ensure_ascii=False
                )
            })

            # Обрабатываем обычное расписание
            if tool_call.name == "create_plan" and result["success"]:

                plan_result = result["result"]
                proposed_plan = plan_result["plan"]

                if proposed_plan:

                    # Формируем расписание
                    lines = ["Proposed schedule:"]

                    for item in proposed_plan:
                        lines.append(
                            f'{item["date"]} | '
                            f'{item["start_time"]}-{item["end_time"]} | '
                            f'{item["title"]}'
                        )

                    # Показываем задачи, для которых не хватило времени
                    for item in plan_result["unscheduled_tasks"]:
                        lines.append(
                            f'Unscheduled: {item["title"]} '
                            f'({item["remaining_minutes"]} minutes)'
                        )

                    lines.append(
                        "\nType 'yes' to save or 'no' to cancel."
                    )

                    answer = "\n".join(lines)

                    messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    manage_agent_state(
                        state,
                        messages=messages,
                        pending_plan=proposed_plan,
                        status="awaiting_confirmation",
                        steps=tool_count
                    )

                    return answer

            # Обрабатываем перенос расписания
            if (
                tool_call.name == "reschedule_tasks"
                and result["success"]
            ):

                proposal = result["result"]

                # Проверяем, достаточно ли свободного времени
                if not proposal["can_reschedule"]:

                    lines = [
                        "Not enough free time to reschedule all tasks."
                    ]

                    for item in proposal["unscheduled_tasks"]:
                        lines.append(
                            f'{item["title"]}: '
                            f'{item["remaining_minutes"]} minutes remaining.'
                        )

                    lines.append(
                        "Please add more availability or "
                        "extend the planning period."
                    )

                    lines.append("No changes were saved.")

                    answer = "\n".join(lines)

                    messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    manage_agent_state(
                        state,
                        messages=messages,
                        pending_plan=None,
                        status="completed",
                        steps=tool_count
                    )

                    return answer

                # Показываем новый занятый интервал
                busy = proposal["busy_time"]

                lines = [
                    "Proposed schedule update:",
                    "",
                    "New busy time:",
                    f'{busy["date"]} | '
                    f'{busy["start_time"]}-{busy["end_time"]}'
                ]

                # Показываем конфликтующие блоки
                if proposal["conflicts"]:

                    lines.append("\nConflicting schedule:")

                    for row in proposal["conflicts"]:
                        lines.append(
                            f'{row[2]} | '
                            f'{row[3]}-{row[4]} | '
                            f'Task ID: {row[1]}'
                        )

                else:
                    lines.append("\nNo schedule conflicts detected.")

                # Показываем новое расписание
                if proposal["plan"]:

                    lines.append("\nNew proposed schedule:")

                    for item in proposal["plan"]:
                        lines.append(
                            f'{item["date"]} | '
                            f'{item["start_time"]}-{item["end_time"]} | '
                            f'{item["title"]}'
                        )

                lines.append(
                    "\nType 'yes' to save or 'no' to cancel."
                )

                answer = "\n".join(lines)

                messages.append({
                    "role": "assistant",
                    "content": answer
                })

                # Сохраняем предложение до подтверждения
                manage_agent_state(
                    state,
                    messages=messages,
                    pending_plan=proposal,
                    status="awaiting_confirmation",
                    steps=tool_count
                )

                return answer


# Запускаем AI Smart Personal Planner
def main():

    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "your_api_key_here":
        print("Error: Please add your OpenAI API key to the .env file.")
        return

    client = OpenAI(api_key=api_key)

    # Создаем базу данных
    create_database()

    # Создаем начальное состояние агента
    state = manage_agent_state()

    print("Welcome to AI Smart Personal Planner!")
    print("Type 'exit' to close the planner.")

    # Продолжаем диалог до выхода пользователя
    while True:

        user_request = input("\nWhat do you want to plan? ")

        if user_request.strip().lower() == "exit":
            print("Goodbye!")
            break

        if not user_request.strip():
            print("Error: Request cannot be empty.")
            continue

        answer = run_agent(
            client,
            user_request,
            state
        )

        print("\nAI Response:")
        print(answer)


if __name__ == "__main__":
    main()