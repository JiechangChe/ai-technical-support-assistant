import pytest

from services.conversation import generate_conversation_title


@pytest.mark.parametrize(
    "content, expected",
    [
        ("ERP系统无法登录", "ERP系统无法登录"),
        ("How to reset my password?", "How to reset my password?"),
        ("  ERP 系统无法登录  ", "ERP 系统无法登录"),
        ("ERP系统\n\n无法\t登录", "ERP系统 无法 登录"),
        ("", "New Chat"),
        ("   \n\t ", "New Chat"),
        ("a" * 30, "a" * 30),
        ("a" * 31, "a" * 30 + "..."),
    ],
)
def test_generate_conversation_title(content, expected):
    result = generate_conversation_title(content)

    assert result == expected