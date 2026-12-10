import json

import pytest

from TikTokLive import TikTokLiveClient
from TikTokLive.client.web.routes import fetch_video_data as video_module
from TikTokLive.client.web.routes.fetch_video_data import (
    VideoFetchQuality,
    VideoQualityUnavailableError,
    resolve_video_quality,
)


def test_requested_quality_is_used_when_published() -> None:
    assert resolve_video_quality({"ld": {}, "hd": {}}, VideoFetchQuality.LD) is VideoFetchQuality.LD


def test_missing_default_falls_back_to_the_nearest_published_quality() -> None:
    # A room seen in the docs published only "hd" and an audio-only "ao" rendition
    assert resolve_video_quality({"ao": {}, "hd": {}}, VideoFetchQuality.LD) is VideoFetchQuality.HD


def test_tie_prefers_the_higher_quality() -> None:
    assert resolve_video_quality({"sd": {}, "uhd": {}}, VideoFetchQuality.HD) is VideoFetchQuality.UHD


def test_no_named_rendition_raises_a_clear_key_error() -> None:
    with pytest.raises(VideoQualityUnavailableError, match="available: ao") as caught:
        resolve_video_quality({"ao": {}}, VideoFetchQuality.LD)
    assert isinstance(caught.value, KeyError)  # code that caught the old KeyError keeps working


def test_recording_uses_the_fallback_rendition_url(monkeypatch: pytest.MonkeyPatch) -> None:
    route = TikTokLiveClient(unique_id="@creator").web.fetch_video_data
    captured: dict = {}

    class FakeFFmpeg:
        def __init__(self, inputs: dict, **_: object) -> None:
            captured["inputs"] = inputs

    monkeypatch.setattr(video_module, "FFmpeg", FakeFFmpeg)
    monkeypatch.setattr(video_module.Thread, "start", lambda self: None)
    stream_data = {"data": {"ao": {"main": {"flv": "https://example.test/ao.flv"}},
                            "hd": {"main": {"flv": "https://example.test/hd.flv"}}}}
    room_info = {"owner": {"display_id": "creator"},
                 "stream_url": {"live_core_sdk_data": {"pull_data": {"stream_data": json.dumps(stream_data)}}}}

    route(output_fp="out.flv", room_info=room_info)

    assert list(captured["inputs"]) == ["https://example.test/hd.flv"]
