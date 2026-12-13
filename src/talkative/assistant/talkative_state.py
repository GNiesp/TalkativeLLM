from enum import Enum, auto


class TalkativeState(Enum):
    WAITING_FOR_WAKE_PHRASE = auto()
    RECORDING_COMMAND = auto()
