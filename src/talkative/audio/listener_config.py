from dataclasses import dataclass
from typing import Final

Device = int | str | None

POSITIVE_FIELDS: Final = ("sample_rate", "channels", "block_ms", "queue_size")


@dataclass(frozen=True)
class ListenerConfig:
    sample_rate: int = 16000
    channels: int = 1
    block_ms: int = 30
    queue_size: int = 1000
    device: Device = None

    def __post_init__(self) -> None:
        invalid = [name for name in POSITIVE_FIELDS if getattr(self, name) <= 0]
        if invalid:
            raise ValueError(f"Parametry muszą być dodatnie: {', '.join(invalid)}")

    @property
    def blocksize(self) -> int:
        return self.sample_rate * self.block_ms // 1000

    @property
    def stream_settings(self) -> dict[str, Device]:
        return dict(
            samplerate=self.sample_rate,
            channels=self.channels,
            blocksize=self.blocksize,
            device=self.device,
            dtype="int16",
        )
