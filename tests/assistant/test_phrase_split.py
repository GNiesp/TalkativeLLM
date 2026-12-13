from talkative.assistant.phrase_split import split_at_phrase


def test_finds_phrase_ignoring_case_and_punctuation() -> None:
    assert split_at_phrase("Hej, Claude! Otwórz Figmę.", ["hej claude"]) == ("", "Otwórz Figmę")


def test_returns_text_around_phrase() -> None:
    assert split_at_phrase("Zmień kolor. To koniec.", ["to koniec"]) == ("Zmień kolor", "")


def test_missing_phrase_gives_none() -> None:
    assert split_at_phrase("Dzień dobry", ["hej claude"]) is None
