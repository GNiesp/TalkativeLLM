import re
from typing import Final

from talkative.assistant.phrase_split import EDGE_PUNCTUATION
from talkative.llm.llm_keywords import LLM_KEYWORDS
from talkative.llm.llm_type import LLMType

POLITE_WORDS: Final = r"proszę|możesz|chcę|żebyś"
LAUNCH_WORDS: Final = (
    r"uruchom\w*|odpal\w*|włącz\w*|otwórz|użyj|użyć|użył\w*|używając|skorzystaj z|za pomocą|przy użyciu"
)
FILLER_WORDS: Final = r"mi|proszę|teraz|program|programu|aplikację|aplikacji"
CONNECTORS: Final = r"i|oraz|żeby|aby|by"
ANTIGRAVITY_NAMES: Final = "|".join(map(re.escape, LLM_KEYWORDS[LLMType.ANTIGRAVITY]))

ANTIGRAVITY_LAUNCH_REQUEST: Final = re.compile(
    rf"(?:\b(?:{CONNECTORS})\W+)?"
    rf"(?:\b(?:{POLITE_WORDS})\W+)*"
    rf"\b(?:{LAUNCH_WORDS})\W+"
    rf"(?:(?:{FILLER_WORDS})\W+)*"
    rf"(?:{ANTIGRAVITY_NAMES})\w*"
    rf"(?:\W+(?:{CONNECTORS})\b)?",
    re.IGNORECASE,
)


def remove_antigravity_launch_request(command: str) -> str:
    return ANTIGRAVITY_LAUNCH_REQUEST.sub("", command).strip(EDGE_PUNCTUATION)
