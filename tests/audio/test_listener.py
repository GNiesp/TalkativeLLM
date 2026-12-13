from typing import Any

import numpy as np
import pytest
from conftest import sounddevice as sd

from talkative.audio.audio_types import Frame
from talkative.audio.listener import Listener
from talkative.audio.listener_config import ListenerConfig
from talkative.audio.microphone_error import MicrophoneError

FRAME: Frame = np.ones((480, 1), np.int16)


def opened_stream_settings() -> dict[str, Any]:
    settings: dict[str, Any] = sd.InputStream.call_args.kwargs
    return settings


def deliver(frame: Frame) -> None:
    opened_stream_settings()["callback"](frame, len(frame), None, None)


def test_opens_stream_with_config() -> None:
    with Listener():
        assert opened_stream_settings()["samplerate"] == 16000
        assert opened_stream_settings()["blocksize"] == 480
        assert opened_stream_settings()["dtype"] == "int16"


def test_start_and_end_are_idempotent() -> None:
    listener = Listener()
    listener.start_listening()
    listener.start_listening()
    assert listener.is_listening
    listener.end_listening()
    listener.end_listening()
    assert not listener.is_listening
    sd.InputStream.assert_called_once()
    sd.InputStream.return_value.close.assert_called_once()


def test_context_manager_stops_listening() -> None:
    with Listener() as listener:
        assert listener.is_listening
    assert not listener.is_listening


def test_frame_reaches_queue_and_callback() -> None:
    received: list[Frame] = []
    with Listener(on_audio=received.append) as listener:
        deliver(FRAME)
        assert received == [listener.frames.get_nowait()]


def test_missing_microphone_raises() -> None:
    sd.InputStream.side_effect = Exception("No input device")
    listener = Listener()
    with pytest.raises(MicrophoneError):
        listener.start_listening()
    assert not listener.is_listening


def test_rejects_non_positive_parameters() -> None:
    with pytest.raises(ValueError, match="block_ms"):
        ListenerConfig(block_ms=0)
