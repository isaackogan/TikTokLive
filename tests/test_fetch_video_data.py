from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from TikTokLive import TikTokLiveClient
from TikTokLive.client.web.routes import fetch_video_data as video_module


def _route_with_finished_ffmpeg() -> video_module.FetchVideoDataRoute:
    route = TikTokLiveClient(unique_id="@creator").web.fetch_video_data
    ffmpeg = MagicMock()
    ffmpeg.process = SimpleNamespace(pid=999_999, poll=lambda: None)
    ffmpeg.run.return_value = None  # FFmpeg exits by itself, as it does when record_for elapses
    route._ffmpeg = ffmpeg
    route._thread = MagicMock()
    return route


def test_recording_that_ends_on_its_own_releases_the_route() -> None:
    route = _route_with_finished_ffmpeg()
    assert route.is_recording

    route._threaded_recording("creator")

    assert not route.is_recording
    assert route.ffmpeg is None


def test_ended_recording_does_not_release_a_newer_recording() -> None:
    route = _route_with_finished_ffmpeg()
    newer = MagicMock()
    route._ffmpeg.run.side_effect = lambda: setattr(route, "_ffmpeg", newer)

    route._threaded_recording("creator")

    assert route.ffmpeg is newer


def test_stop_does_not_kill_an_ffmpeg_process_that_already_exited(monkeypatch: pytest.MonkeyPatch) -> None:
    route = _route_with_finished_ffmpeg()
    route._ffmpeg.process = SimpleNamespace(pid=999_999, poll=lambda: 0)
    kill = MagicMock(side_effect=PermissionError("[WinError 5] Access is denied"))
    monkeypatch.setattr(video_module.os, "kill", kill)

    route.stop()

    kill.assert_not_called()
    assert not route.is_recording


def test_stop_tolerates_ffmpeg_exiting_just_before_the_kill(monkeypatch: pytest.MonkeyPatch) -> None:
    route = _route_with_finished_ffmpeg()
    monkeypatch.setattr(video_module.os, "kill", MagicMock(side_effect=ProcessLookupError))

    route.stop()

    assert not route.is_recording
