from typing import Final

from talkative.llm.llm_type import LLMType

DEFAULT_LLM: Final = LLMType.CLAUDE_CODE

LLM_KEYWORDS: Final[dict[LLMType, tuple[str, ...]]] = {
    LLMType.ANTIGRAVITY: ("antigravity", "anti gravity", "anti-gravity", "antygrawit"),
    LLMType.CLAUDE_CODE: ("claude", "klaud"),
}
