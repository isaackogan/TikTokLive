from unittest.mock import AsyncMock, MagicMock

from TikTokLive import TikTokLiveClient


def _client_with_mocked_get(payload: dict) -> TikTokLiveClient:
    client = TikTokLiveClient(unique_id="@creator")
    response = MagicMock()
    response.json.return_value = {"data": payload}
    client.web.get = AsyncMock(return_value=response)
    return client


async def test_fetch_gift_list_sends_the_requested_room_id() -> None:
    client = _client_with_mocked_get({"gifts": [{"id": 5655}]})

    data = await client.web.fetch_gift_list(room_id="7300000000000000000")

    assert data == {"gifts": [{"id": 5655}]}
    assert client.web.get.await_args.kwargs["extra_params"] == {"room_id": "7300000000000000000"}


async def test_fetch_gift_list_without_room_id_keeps_the_base_params() -> None:
    client = _client_with_mocked_get({"gifts": []})

    await client.web.fetch_gift_list()

    assert client.web.get.await_args.kwargs["extra_params"] is None


def test_requested_room_id_overrides_the_base_room_id() -> None:
    client = TikTokLiveClient(unique_id="@creator")
    client.web.params["room_id"] = "111"

    url = client.web.build_url("https://webcast.tiktok.com/webcast/gift/list/", {"room_id": "222"})

    assert url.params["room_id"] == "222"
