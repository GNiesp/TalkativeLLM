from types import SimpleNamespace
from unittest import mock

import numpy as np
from conftest import faster_whisper

from talkative.audio.audio_types import Frame
from talkative.speech.speech_to_text_config import SpeechToTextConfig
from talkative.speech.speech_to_text_converter import SpeechToTextConverter, to_whisper_audio

FRAME: Frame = np.full((480, 1), 16384, np.int16)


def model() -> mock.MagicMock:
    whisper_model: mock.MagicMock = faster_whisper.WhisperModel.return_value
    return whisper_model


def test_frames_become_flat_float_audio() -> None:
    audio = to_whisper_audio([FRAME, FRAME])
    assert audio.dtype == np.float32
    assert audio.shape == (960,)
    assert audio[0] == 0.5


def test_loads_model_from_config() -> None:
    SpeechToTextConverter(SpeechToTextConfig(model_size="medium"))
    assert faster_whisper.WhisperModel.call_args.args == ("medium",)


def test_joins_segments_into_text() -> None:
    model().transcribe.return_value = ([SimpleNamespace(text=" Hej "), SimpleNamespace(text=" Claude")], None)
    text = SpeechToTextConverter().convert_to_text([FRAME])
    assert text == "Hej Claude"
    assert model().transcribe.call_args.kwargs["language"] == "pl"
    assert model().transcribe.call_args.kwargs["vad_filter"] is True


def test_no_frames_give_empty_text() -> None:
    assert SpeechToTextConverter().convert_to_text([]) == ""
    model().transcribe.assert_not_called()
