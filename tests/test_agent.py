from types import SimpleNamespace
from unittest.mock import Mock

from src import main


# Создаём имитацию ответа AI-модели
def make_response(output, text=""):
    return SimpleNamespace(
        status="completed",
        output=output,
        output_text=text
    )


# Создаём имитацию вызова инструмента
def make_tool_call(name, arguments, call_id="call_1"):
    return SimpleNamespace(
        type="function_call",
        name=name,
        arguments=arguments,
        call_id=call_id
    )


# Проверяем обычный ответ без использования инструментов
def test_agent_text_response():
    client = Mock()

    client.responses.create.return_value = make_response(
        [], "Here is your study plan."
    )

    result = main.run_agent(client, "Create a study plan.")

    assert result == "Here is your study plan."
    assert client.responses.create.call_count == 1


# Проверяем выполнение одного инструмента
def test_agent_tool_execution(monkeypatch):
    client = Mock()

    client.responses.create.side_effect = [
        make_response([
            make_tool_call("get_tasks", "{}")
        ]),
        make_response([], "You have no saved tasks.")
    ]

    execute = Mock(return_value={
        "success": True,
        "result": []
    })

    monkeypatch.setattr(main, "execute_tool", execute)

    result = main.run_agent(client, "Show my tasks.")

    execute.assert_called_once_with("get_tasks", {})
    assert result == "You have no saved tasks."
    assert client.responses.create.call_count == 2


# Проверяем последовательное выполнение двух инструментов
def test_agent_multi_step(monkeypatch):
    client = Mock()

    client.responses.create.side_effect = [
        make_response([
            make_tool_call("get_tasks", "{}", "call_1")
        ]),
        make_response([
            make_tool_call(
                "update_priority",
                '{"task_id": 1, "new_priority": "high"}',
                "call_2"
            )
        ]),
        make_response([], "Task priority updated.")
    ]

    execute = Mock(side_effect=[
        {
            "success": True,
            "result": [
                (1, "Study Python", "Study", None,
                 "medium", 60, "pending")
            ]
        },
        {"success": True, "result": True}
    ])

    monkeypatch.setattr(main, "execute_tool", execute)

    result = main.run_agent(
        client, "Find Study Python and change its priority."
    )

    assert execute.call_count == 2
    assert execute.call_args_list[0].args == ("get_tasks", {})
    assert execute.call_args_list[1].args == (
        "update_priority",
        {"task_id": 1, "new_priority": "high"}
    )

    assert result == "Task priority updated."
    assert client.responses.create.call_count == 3


# Проверяем обработку неправильного JSON
def test_agent_invalid_json(monkeypatch):
    client = Mock()

    client.responses.create.side_effect = [
        make_response([
            make_tool_call("add_task", "invalid json")
        ]),
        make_response([], "Invalid task information.")
    ]

    execute = Mock()
    monkeypatch.setattr(main, "execute_tool", execute)

    result = main.run_agent(client, "Add a task.")

    execute.assert_not_called()
    assert result == "Invalid task information."


# Проверяем остановку агента при достижении лимита
def test_agent_step_limit(monkeypatch):
    client = Mock()

    client.responses.create.return_value = make_response([
        make_tool_call("get_tasks", "{}")
    ])

    execute = Mock(return_value={
        "success": True,
        "result": []
    })

    monkeypatch.setattr(main, "execute_tool", execute)

    result = main.run_agent(client, "Show my tasks.")

    assert execute.call_count == main.MAX_STEPS
    assert "Tool limit reached" in result