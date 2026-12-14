import pytest

from talkative.llm.llm_choice import choose_llm
from talkative.llm.llm_type import LLMType


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("Użyj Antigravity i popraw testy", LLMType.ANTIGRAVITY),
        ("Uruchom anti-gravity", LLMType.ANTIGRAVITY),
        ("niech antygrawitacja to zrobi", LLMType.ANTIGRAVITY),
        ("Claude, popraw testy", LLMType.CLAUDE_CODE),
        ("popraw testy", LLMType.CLAUDE_CODE),
    ],
)
def test_chooses_llm_named_in_command(command: str, expected: LLMType) -> None:
    assert choose_llm(command) is expected
