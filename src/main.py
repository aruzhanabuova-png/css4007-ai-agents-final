import os
import json
from dotenv import load_dotenv
from openai import OpenAI

from src.database import create_database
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
"""


# Обрабатываем запрос пользователя и выполняем инструменты
def run_agent(client, user_request):
    messages = [
        {"role": "user", "content": user_request}
    ]

    tool_count = 0

    while True:
        # Отправляем запрос модели вместе с инструментами
        response = client.responses.create(
            model=MODEL,
            instructions=INSTRUCTIONS,
            input=messages,
            tools=TOOLS,
            parallel_tool_calls=False
        )

        # Проверяем, успешно ли модель обработала запрос
        if response.status != "completed":
            return "Error: AI response was not completed."

        # Сохраняем ответ модели
        messages.extend(response.output)

        # Находим запросы на вызов инструментов
        tool_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        # Если инструменты больше не нужны, возвращаем ответ
        if not tool_calls:
            return response.output_text or "No final response."

        for tool_call in tool_calls:

            # Ограничиваем количество вызовов
            if tool_count >= MAX_STEPS:
                return "Tool limit reached. Please check saved tasks before retrying."

            tool_count += 1

            # Показываем выбранный инструмент
            print(f"\nTool selected: {tool_call.name}")

            try:
                # Преобразуем JSON в словарь Python
                arguments = json.loads(tool_call.arguments)

                # Выполняем выбранный инструмент
                result = execute_tool(tool_call.name, arguments)

            except json.JSONDecodeError:
                result = {
                    "success": False,
                    "error": "Invalid JSON arguments."
                }

            print(f"Tool result: {result}")

            # Передаём результат выполнения обратно модели
            messages.append({
                "type": "function_call_output",
                "call_id": tool_call.call_id,
                "output": json.dumps(result, ensure_ascii=False)
            })


# Запускаем AI Smart Personal Planner
def main():
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "your_api_key_here":
        print("Error: Please add your OpenAI API key to the .env file.")
        return

    client = OpenAI(api_key=api_key)

    # Создаём базу данных, если её ещё нет
    create_database()

    print("Welcome to AI Smart Personal Planner!")

    user_request = input("What do you want to plan? ")

    if not user_request.strip():
        print("Error: Request cannot be empty.")
        return

    answer = run_agent(client, user_request)

    print("\nAI Response:")
    print(answer)


if __name__ == "__main__":
    main()