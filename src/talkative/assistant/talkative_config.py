from dataclasses import dataclass

from talkative.audio.listener_config import ListenerConfig
from talkative.audio.speech_segmenter_config import SpeechSegmenterConfig
from talkative.speech.speech_to_text_config import SpeechToTextConfig


@dataclass(frozen=True)
class TalkativeConfig:
    listener: ListenerConfig = ListenerConfig()
    segmenter: SpeechSegmenterConfig = SpeechSegmenterConfig()
    speech_to_text: SpeechToTextConfig = SpeechToTextConfig()
    wake_phrases: tuple[str, ...] = ("hej claude", "hey claude", "hej klaud", "hej cloud")
    end_phrases: tuple[str, ...] = ("to koniec",)
    frame_timeout_s: float = 1.0
