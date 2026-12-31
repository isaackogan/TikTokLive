from unittest.mock import AsyncMock

import pytest

from TikTokLive import TikTokLiveClient
from TikTokLive.client.errors import AuthenticatedWebSocketConnectionError
from TikTokLive.client.web.routes.fetch_signed_websocket import WebcastPlatform


async def test_session_is_not_sent_to_a_sign_server_that_is_not_whitelisted(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIGN_API_URL", "https://third-party.example")
    monkeypatch.setenv("WHITELIST_AUTHENTICATED_SESSION_ID_HOST", "api.eulerstream.com")
    client = TikTokLiveClient(unique_id="@creator")
    client.web.set_session("session-id", "useast1a")
    sent = AsyncMock()
    monkeypatch.setattr(client.web.signer.sdk_client.get_async_httpx_client(), "request", sent)

    try:
        with pytest.raises(AuthenticatedWebSocketConnectionError):
            await client.web.fetch_signed_websocket(WebcastPlatform.WEB, room_id=1)
        sent.assert_not_called()
    finally:
        await client.web.close()
