import numpy as np

from talkative.audio.audio_types import Frame
from talkative.audio.speech_segmenter import SpeechSegmenter
from talkative.audio.speech_segmenter_config import SpeechSegmenterConfig

SILENCE: Frame = np.zeros((480, 1), np.int16)
SPEECH: Frame = np.full((480, 1), 5000, np.int16)
CONFIG = SpeechSegmenterConfig(end_silence_frames=2, preroll_frames=1)


def feed(segmenter: SpeechSegmenter, frames: list[Frame]) -> list[list[Frame]]:
    results = [segmenter.add(frame) for frame in frames]
    return [utterance for utterance in results if utterance]


def test_silence_gives_no_utterance() -> None:
    assert feed(SpeechSegmenter(CONFIG), [SILENCE] * 10) == []


def test_utterance_ends_after_silence() -> None:
    utterances = feed(SpeechSegmenter(CONFIG), [SILENCE, SILENCE, SPEECH, SPEECH, SILENCE, SILENCE])
    assert len(utterances) == 1
    assert len(utterances[0]) == 5


def test_short_pause_keeps_utterance_open() -> None:
    utterances = feed(SpeechSegmenter(CONFIG), [SPEECH, SILENCE, SPEECH, SILENCE, SILENCE])
    assert [len(utterance) for utterance in utterances] == [5]
