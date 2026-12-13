from collections import deque

from talkative.audio.audio_types import Frame
from talkative.audio.loudness import loudness
from talkative.audio.speech_segmenter_config import SpeechSegmenterConfig


class SpeechSegmenter:
    def __init__(self, config: SpeechSegmenterConfig = SpeechSegmenterConfig()) -> None:
        self.config = config
        self.preroll: deque[Frame] = deque(maxlen=config.preroll_frames)
        self.utterance: list[Frame] = []
        self.silent_frames = 0

    @property
    def is_collecting(self) -> bool:
        return bool(self.utterance)

    def add(self, frame: Frame) -> list[Frame] | None:
        is_speech = loudness(frame) >= self.config.loudness_threshold
        if not self.is_collecting and not is_speech:
            self.preroll.append(frame)
            return None
        if not self.is_collecting:
            self.utterance = [*self.preroll, frame]
            self.preroll.clear()
            self.silent_frames = 0
            return None
        self.utterance.append(frame)
        self.silent_frames = 0 if is_speech else self.silent_frames + 1
        if self.silent_frames < self.config.end_silence_frames:
            return None
        return self._finish_utterance()

    def _finish_utterance(self) -> list[Frame]:
        utterance = self.utterance
        self.utterance = []
        return utterance
