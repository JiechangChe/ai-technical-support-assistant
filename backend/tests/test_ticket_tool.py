
import pytest

from unittest.mock import MagicMock, patch

from ai.tools import create_ticket_tool


@pytest.mark.parametrize(
    "title, description",
    [
        pytest.param(
            "",
            "系统无法正常启动",
            id="empty_title",
        ),
        pytest.param(
            "   ",
            "系统无法正常启动",
            id="whitespace_title",
        ),
        pytest.param(
            "系统启动失败",
            "",
            id="empty_description",
        ),
        pytest.param(
            "A" * 151,
            "系统无法正常启动",
            id="title_too_long",
        ),
        pytest.param(
            "系统启动失败",
            "A" * 2001,
            id="description_too_long",
        ),
        pytest.param(
            123,
            "系统无法正常启动",
            id="invalid_title_type",
        ),
    ],
)
def test_invalid_ticket_arguments(
    title,
    description,
):
    db = MagicMock()

    with patch(
        "ai.tools.create_ticket"
    ) as mock_create_ticket:

        result = create_ticket_tool(
            db=db,
            conversation_id=1,
            title=title,
            description=description,
        )

    assert result["success"] is False
    assert "error" in result

    mock_create_ticket.assert_not_called()
    db.commit.assert_not_called()
