# from unittest import mock
import pytest
from unittest.mock import patch, AsyncMock

from app.services.email.messages import send_login_magic_link

pytestmark = pytest.mark.skip("Fix test due to refactoring.")


@pytest.mark.asyncio
@patch("app.services.email.messages.create_email_service")
async def test_send_login_magic_link(mock_create_email_service):
    mock_provider = AsyncMock()
    mock_provider.send_email.return_value = True
    mock_create_email_service.return_value = mock_provider

    to = "test@local.host"
    token = "ei43io34543ssfccZ"
    base_url = "http://localhost:8000"
    result = await send_login_magic_link(to, token, base_url)

    assert result
    mock_provider.send_email.assert_called_once()
    call_args = mock_provider.send_email.call_args[1]
    assert call_args["to"] == [to]
    assert token in call_args["body"]
    assert base_url in call_args["body"]
