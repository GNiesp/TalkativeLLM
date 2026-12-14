from dataclasses import dataclass
from typing import Final

POSITIVE_FIELDS: Final = ("loudness_threshold", "end_silence_frames", "preroll_frames")


@dataclass(frozen=True)
class SpeechSegmenterConfig:
    loudness_threshold: float = 150.0
    end_silence_frames: int = 27
    preroll_frames: int = 10

    def __post_init__(self) -> None:
        invalid = [name for name in POSITIVE_FIELDS if getattr(self, name) <= 0]
        if invalid:
            raise ValueError(f"Parametry muszą być dodatnie: {', '.join(invalid)}")
