from collections.abc import Sequence
from typing import Final

import numpy as np
from faster_whisper import WhisperModel
from numpy.typing import NDArray

from talkative.audio.audio_types import Frame
from talkative.speech.speech_to_text_config import SpeechToTextConfig

INT16_FULL_SCALE: Final = 32768.0


def to_whisper_audio(frames: Sequence[Frame]) -> NDArray[np.float32]:
    samples = np.concatenate([frame.reshape(-1) for frame in frames])
    return samples.astype(np.float32) / INT16_FULL_SCALE


class SpeechToTextConverter:
    def __init__(self, config: SpeechToTextConfig = SpeechToTextConfig()) -> None:
        self.config = config
        self.model = WhisperModel(config.model_size, device=config.device, compute_type=config.compute_type)

    def convert_to_text(self, frames: Sequence[Frame]) -> str:
        if not frames:
            return ""
        segments, _ = self.model.transcribe(
            to_whisper_audio(frames),
            language=self.config.language,
            initial_prompt=self.config.vocabulary_hint,
            vad_filter=True,
        )
        return " ".join(segment.text.strip() for segment in segments)
