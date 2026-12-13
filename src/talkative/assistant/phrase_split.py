import re
from collections.abc import Sequence
from typing import Final

EDGE_PUNCTUATION: Final = " ,.!?"


def phrase_pattern(phrase: str) -> re.Pattern[str]:
    words = map(re.escape, phrase.split())
    return re.compile(r"\W+".join(words), re.IGNORECASE)


def split_at_phrase(text: str, phrases: Sequence[str]) -> tuple[str, str] | None:
    for phrase in phrases:
        match = phrase_pattern(phrase).search(text)
        if match:
            before = text[: match.start()].strip(EDGE_PUNCTUATION)
            after = text[match.end() :].strip(EDGE_PUNCTUATION)
            return before, after
    return None
