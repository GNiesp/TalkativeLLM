from unittest import mock

import pytest

from talkative.llm.llm_commands import LAUNCH_COMMANDS
from talkative.llm.llm_launcher import LLMLauncher
from talkative.llm.llm_not_found_error import LLMNotFoundError
from talkative.llm.llm_type import LLMType

CLAUDE_PATH = "/usr/bin/claude"


def test_launches_claude_code(monkeypatch: pytest.MonkeyPatch) -> None:
    popen = mock.Mock()
    monkeypatch.setattr("shutil.which", lambda program: CLAUDE_PATH)
    monkeypatch.setattr("subprocess.Popen", popen)

    process = LLMLauncher().launch_llm(LLMType.CLAUDE_CODE)

    popen.assert_called_once_with([CLAUDE_PATH])
    assert process is popen.return_value


def test_missing_program_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("shutil.which", lambda program: None)
    with pytest.raises(LLMNotFoundError, match="claude"):
        LLMLauncher().launch_llm(LLMType.CLAUDE_CODE)


def test_every_llm_type_has_command() -> None:
    assert set(LAUNCH_COMMANDS) == set(LLMType)
