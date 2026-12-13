from dataclasses import dataclass


@dataclass(frozen=True)
class SpeechToTextConfig:
    model_size: str = "small"
    language: str = "pl"
    device: str = "auto"
    compute_type: str = "int8"
    vocabulary_hint: str = "Hej Claude. To koniec."
