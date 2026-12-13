from typing import Final

from talkative.llm.llm_type import LLMType

LAUNCH_COMMANDS: Final[dict[LLMType, list[str]]] = {
    LLMType.CLAUDE_CODE: ["claude"],
}
