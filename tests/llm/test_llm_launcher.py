import os
from pathlib import Path
from unittest import mock

import pytest

from talkative.llm.llm_commands import (
    CLOSE_WHEN_DONE_SETTINGS,
    LAUNCH_COMMANDS,
    PROMPT_OPTIONS,
    TERMINAL_COMMAND,
)
from talkative.llm.llm_launcher import LLMLauncher
from talkative.llm.llm_not_found_error import LLMNotFoundError
from talkative.llm.llm_type import LLMType

CLAUDE_PATH = "/usr/bin/claude"
AGY_PATH = "/usr/bin/agy"
SCREENSHOT = Path("/tmp/talkative-test/screenshot.png")
PROMPT = "zmień kolor przycisku"


def test_launches_claude_code_in_new_terminal_with_prompt(monkeypatch: pytest.MonkeyPatch) -> None:
    popen = mock.Mock()
    monkeypatch.setattr("shutil.which", lambda program: CLAUDE_PATH)
    monkeypatch.setattr("subprocess.Popen", popen)

    process = LLMLauncher().launch_llm(LLMType.CLAUDE_CODE, PROMPT)

    popen.assert_called_once_with(
        [*TERMINAL_COMMAND, os.getcwd(), CLAUDE_PATH, "--settings", CLOSE_WHEN_DONE_SETTINGS, PROMPT]
    )
    assert process is popen.return_value


def test_launches_antigravity_interactively(monkeypatch: pytest.MonkeyPatch) -> None:
    popen = mock.Mock()
    monkeypatch.setattr("shutil.which", lambda program: AGY_PATH)
    monkeypatch.setattr("subprocess.Popen", popen)

    LLMLauncher().launch_llm(LLMType.ANTIGRAVITY, PROMPT)

    popen.assert_called_once_with([*TERMINAL_COMMAND, os.getcwd(), AGY_PATH, "-i", PROMPT])


@pytest.mark.parametrize("llm", LLMType)
def test_screenshot_is_mentioned_in_prompt(monkeypatch: pytest.MonkeyPatch, llm: LLMType) -> None:
    popen = mock.Mock()
    monkeypatch.setattr("shutil.which", lambda program: program)
    monkeypatch.setattr("subprocess.Popen", popen)

    LLMLauncher().launch_llm(llm, PROMPT, SCREENSHOT)

    program, *arguments = LAUNCH_COMMANDS[llm]
    *command, prompt = popen.call_args.args[0]
    assert command == [*TERMINAL_COMMAND, os.getcwd(), program, *arguments, *PROMPT_OPTIONS[llm]]
    assert prompt.startswith(PROMPT)
    assert prompt.endswith(f"@{SCREENSHOT}")


def test_empty_prompt_launches_program_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    popen = mock.Mock()
    monkeypatch.setattr("shutil.which", lambda program: AGY_PATH)
    monkeypatch.setattr("subprocess.Popen", popen)

    LLMLauncher().launch_llm(LLMType.ANTIGRAVITY, "", SCREENSHOT)

    popen.assert_called_once_with([*TERMINAL_COMMAND, os.getcwd(), AGY_PATH])


def test_missing_program_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("shutil.which", lambda program: None)
    with pytest.raises(LLMNotFoundError, match="claude"):
        LLMLauncher().launch_llm(LLMType.CLAUDE_CODE, PROMPT)


def test_every_llm_type_has_command() -> None:
    assert set(LAUNCH_COMMANDS) == set(LLMType)
    assert set(PROMPT_OPTIONS) == set(LLMType)
