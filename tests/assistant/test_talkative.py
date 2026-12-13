from talkative.assistant.talkative import Talkative
from talkative.assistant.talkative_state import TalkativeState


def test_ignores_speech_before_wake_phrase() -> None:
    talkative = Talkative()
    talkative.handle_text("Zrób kawę")
    assert talkative.state is TalkativeState.WAITING_FOR_WAKE_PHRASE
    assert talkative.text_buffer == []


def test_wake_phrase_starts_recording_rest_of_text() -> None:
    talkative = Talkative()
    talkative.handle_text("Hej Claude, zmień kolor przycisku")
    assert talkative.state is TalkativeState.RECORDING_COMMAND
    assert talkative.command == "zmień kolor przycisku"


def test_end_phrase_returns_to_waiting_and_keeps_buffer() -> None:
    talkative = Talkative()
    talkative.handle_text("Hej Claude.")
    talkative.handle_text("Zmień kolor na niebieski.")
    talkative.handle_text("I powiększ czcionkę. To koniec.")
    assert talkative.state is TalkativeState.WAITING_FOR_WAKE_PHRASE
    assert talkative.command == "Zmień kolor na niebieski. I powiększ czcionkę"


def test_whole_command_in_one_utterance() -> None:
    talkative = Talkative()
    talkative.handle_text("Hej Claude, usuń ramkę, to koniec")
    assert talkative.state is TalkativeState.WAITING_FOR_WAKE_PHRASE
    assert talkative.command == "usuń ramkę"


def test_new_wake_phrase_clears_previous_command() -> None:
    talkative = Talkative()
    talkative.handle_text("Hej Claude, pierwsze. To koniec.")
    talkative.handle_text("Hej Claude, drugie")
    assert talkative.command == "drugie"
