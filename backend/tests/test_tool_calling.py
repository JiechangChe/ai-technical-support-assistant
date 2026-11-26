import json
import pytest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from sqlalchemy.exc import SQLAlchemyError
from services.ai import generate_tool_response


def build_tool_call(
    name="create_ticket",
    arguments=None,
    call_id="call_001",
):
    if arguments is None:
        arguments = json.dumps(
            {
                "title": "系统启动失败",
                "description": "用户反馈系统无法正常启动",
            },
            ensure_ascii=False,
        )

    return SimpleNamespace(
        id=call_id,
        type="function",
        function=SimpleNamespace(
            name=name,
            arguments=arguments,
        ),
    )


def build_llm_response(tool_calls):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason=(
                    "tool_calls" if tool_calls else "stop"
                ),
                message=SimpleNamespace(
                    content=None,
                    tool_calls=tool_calls,
                )
            )
        ]
    )


def test_llm_request_failure():
    # Arrange
    db = MagicMock()

    messages = [
        {
            "role": "user",
            "content": "系统无法正常启动",
        }
    ]

    # Simulate an LLM API failure.
    with patch(
        "services.ai.llm_client.generate_with_tools"
    ) as mock_generate:

        mock_generate.side_effect = RuntimeError(
            "API connection failed"
        )

        # Act
        result = generate_tool_response(
            db=db,
            conversation_id=1,
            messages=messages,
        )

    # Assert
    assert isinstance(result, str)
    assert "无法完成工单创建请求" in result

    mock_generate.assert_called_once()
    db.add.assert_not_called()
    db.commit.assert_not_called()


@pytest.mark.parametrize(
    "tool_calls, expected_message",
    [
        pytest.param(
            None,
            "尚未执行工单创建",
            id="no_tool_call",
        ),
        pytest.param(
            [
                build_tool_call(call_id="call_001"),
                build_tool_call(call_id="call_002"),
            ],
            "多个工单创建操作",
            id="multiple_tool_calls",
        ),
        pytest.param(
            [build_tool_call(name="unknown_tool")],
            "暂不支持该操作",
            id="unknown_tool",
        ),
        pytest.param(
            [build_tool_call(arguments="{invalid json")],
            "工单信息格式有误",
            id="invalid_json",
        ),
        pytest.param(
            [
                build_tool_call(
                    arguments=json.dumps(
                        {"title": "系统启动失败"}
                    )
                )
            ],
            "工单信息不完整",
            id="missing_argument",
        ),
        pytest.param(
            [
                build_tool_call(
                    arguments=json.dumps(
                        {
                            "title": "系统启动失败",
                            "description": "系统无法正常启动",
                            "priority": "HIGH",
                        }
                    )
                )
            ],
            "包含无效字段",
            id="extra_argument",
        ),
        pytest.param(
            [
                build_tool_call(
                    arguments=json.dumps(
                        {
                            "title": 123,
                            "description": "系统无法正常启动",
                        }
                    )
                )
            ],
            "标题或描述格式有误",
            id="invalid_argument_type",
        ),
    ],
)
def test_invalid_tool_calls(
    tool_calls,
    expected_message,
):
    # Arrange
    db = MagicMock()

    messages = [
        {
            "role": "user",
            "content": "系统无法正常启动",
        }
    ]

    mock_tool = MagicMock()

    with patch(
        "services.ai.llm_client.generate_with_tools",
        return_value=build_llm_response(tool_calls),
    ), patch.dict(
        "services.ai.TOOL_FUNCTIONS",
        {"create_ticket": mock_tool},
        clear=True,
    ), patch(
        "services.ai.llm_client.generate"
    ) as mock_final_generate:

        # Act
        result = generate_tool_response(
            db=db,
            conversation_id=1,
            messages=messages,
        )

    # Assert
    assert isinstance(result, str)
    assert expected_message in result

    mock_tool.assert_not_called()
    mock_final_generate.assert_not_called()
    db.add.assert_not_called()
    db.commit.assert_not_called()

@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def messages():
    return [
        {
            "role": "user",
            "content": "系统无法正常启动",
        }
    ]


@pytest.fixture
def successful_tool_result():
    return {
        "success": True,
        "ticket_id": 101,
        "status": "OPEN",
        "priority": "MEDIUM",
        "category": "GENERAL",
    }



def test_successful_tool_call(
    db,
    messages,
    successful_tool_result,
):
    mock_tool = MagicMock(
        return_value=successful_tool_result
    )

    with patch(
        "services.ai.llm_client.generate_with_tools",
        return_value=build_llm_response(
            [build_tool_call()]
        ),
    ), patch.dict(
        "services.ai.TOOL_FUNCTIONS",
        {"create_ticket": mock_tool},
        clear=True,
    ), patch(
        "services.ai.llm_client.generate"
    ) as mock_final_generate:

        result = generate_tool_response(
            db=db,
            conversation_id=1,
            messages=messages,
        )

    assert isinstance(result, str)
    assert "已成功创建" in result
    assert "#101" in result
    assert "OPEN" in result
    assert "MEDIUM" in result
    assert "GENERAL" in result

    mock_tool.assert_called_once_with(
        db=db,
        conversation_id=1,
        title="系统启动失败",
        description="用户反馈系统无法正常启动",
    )

    mock_final_generate.assert_not_called()
    db.rollback.assert_not_called()


def test_tool_returns_failure(db, messages):
    mock_tool = MagicMock(
        return_value={
            "success": False,
            "error": "CONVERSATION_NOT_FOUND",
        }
    )

    with patch(
        "services.ai.llm_client.generate_with_tools",
        return_value=build_llm_response(
            [build_tool_call()]
        ),
    ), patch.dict(
        "services.ai.TOOL_FUNCTIONS",
        {"create_ticket": mock_tool},
        clear=True,
    ), patch(
        "services.ai.llm_client.generate"
    ) as mock_final_generate:

        result = generate_tool_response(
            db=db,
            conversation_id=1,
            messages=messages,
        )

    assert isinstance(result, str)
    assert "无法确认工单创建结果" in result

    mock_tool.assert_called_once()
    mock_final_generate.assert_not_called()


def test_tool_execution_failure(db, messages):
    mock_tool = MagicMock(
        side_effect=SQLAlchemyError(
            "Database connection failed"
        )
    )

    with patch(
        "services.ai.llm_client.generate_with_tools",
        return_value=build_llm_response(
            [build_tool_call()]
        ),
    ), patch.dict(
        "services.ai.TOOL_FUNCTIONS",
        {"create_ticket": mock_tool},
        clear=True,
    ), patch(
        "services.ai.llm_client.generate"
    ) as mock_final_generate:

        result = generate_tool_response(
            db=db,
            conversation_id=1,
            messages=messages,
        )

    assert isinstance(result, str)
    assert "创建工单时遇到了问题" in result

    mock_tool.assert_called_once()
    db.rollback.assert_called_once()
    mock_final_generate.assert_not_called()

@pytest.mark.parametrize(
    "tool_result",
    [
        pytest.param(
            None,
            id="empty_result",
        ),
        pytest.param(
            "success",
            id="invalid_result_type",
        ),
        pytest.param(
            {"success": True},
            id="missing_ticket_id",
        ),
        pytest.param(
            {
                "success": True,
                "ticket_id": 101,
            },
            id="missing_ticket_details",
        ),
    ],
)
def test_invalid_tool_result(
    db,
    messages,
    tool_result,
):
    mock_tool = MagicMock(
        return_value=tool_result
    )

    with patch(
        "services.ai.llm_client.generate_with_tools",
        return_value=build_llm_response(
            [build_tool_call()]
        ),
    ), patch.dict(
        "services.ai.TOOL_FUNCTIONS",
        {"create_ticket": mock_tool},
        clear=True,
    ), patch(
        "services.ai.llm_client.generate"
    ) as mock_final_generate:

        result = generate_tool_response(
            db=db,
            conversation_id=1,
            messages=messages,
        )

    assert isinstance(result, str)
    assert "无法确认工单创建结果" in result
    assert "已成功创建" not in result

    mock_tool.assert_called_once()
    mock_final_generate.assert_not_called()
