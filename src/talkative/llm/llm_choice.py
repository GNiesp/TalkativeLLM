from talkative.llm.llm_keywords import DEFAULT_LLM, LLM_KEYWORDS
from talkative.llm.llm_type import LLMType


def choose_llm(command: str) -> LLMType:
    lowered = command.lower()
    for llm, keywords in LLM_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return llm
    return DEFAULT_LLM
