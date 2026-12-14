from pathlib import Path
from unittest import mock

import pytest

from talkative.assistant.talkative import Talkative
from talkative.assistant.talkative_state import TalkativeState
from talkative.llm.llm_launcher import LLMLauncher
from talkative.llm.llm_not_found_error import LLMNotFoundError
from talkative.llm.llm_type import LLMType
from talkative.screen.screenshot_error import ScreenshotError
from talkative.screen.screenshot_maker import ScreenshotMaker

SCREENSHOT = Path("/tmp/talkative-test/screenshot.png")


@pytest.fixture(autouse=True)
def launch_llm(monkeypatch: pytest.MonkeyPatch) -> mock.Mock:
    launch = mock.Mock()
    monkeypatch.setattr(LLMLauncher, "launch_llm", launch)
    return launch


@pytest.fixture(autouse=True)
def make_screenshot(monkeypatch: pytest.MonkeyPatch) -> mock.Mock:
    make = mock.Mock(return_value=SCREENSHOT)
    monkeypatch.setattr(ScreenshotMaker, "make_screenshot", make)
    return make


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


def test_end_phrase_launches_claude_by_default(launch_llm: mock.Mock) -> None:
    Talkative().handle_text("Hej Claude, usuń ramkę, to koniec")
    launch_llm.assert_called_once_with(LLMType.CLAUDE_CODE, "usuń ramkę", SCREENSHOT)


def test_end_phrase_launches_llm_named_in_command(launch_llm: mock.Mock) -> None:
    Talkative().handle_text("Hej Claude, niech Antigravity usunie ramkę, to koniec")
    launch_llm.assert_called_once_with(LLMType.ANTIGRAVITY, "niech Antigravity usunie ramkę", SCREENSHOT)


def test_failed_screenshot_launches_llm_without_it(
    launch_llm: mock.Mock, make_screenshot: mock.Mock
) -> None:
    make_screenshot.side_effect = ScreenshotError("brak")
    Talkative().handle_text("Hej Claude, usuń ramkę, to koniec")
    launch_llm.assert_called_once_with(LLMType.CLAUDE_CODE, "usuń ramkę", None)


@pytest.mark.parametrize(
    ("command", "prompt"),
    [("uruchom Antigravity", ""), ("uruchom Antigravity i usuń ramkę", "usuń ramkę")],
)
def test_launch_request_is_not_passed_to_antigravity(
    launch_llm: mock.Mock, command: str, prompt: str
) -> None:
    Talkative().handle_text(f"Hej Claude, {command}, to koniec")
    launch_llm.assert_called_once_with(LLMType.ANTIGRAVITY, prompt, SCREENSHOT)


def test_empty_command_launches_nothing(launch_llm: mock.Mock) -> None:
    Talkative().handle_text("Hej Claude, to koniec")
    launch_llm.assert_not_called()


def test_missing_llm_keeps_listening(launch_llm: mock.Mock) -> None:
    launch_llm.side_effect = LLMNotFoundError("brak")
    talkative = Talkative()
    talkative.handle_text("Hej Claude, usuń ramkę, to koniec")
    assert talkative.state is TalkativeState.WAITING_FOR_WAKE_PHRASE
