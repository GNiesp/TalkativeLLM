import pytest

from talkative.llm.launch_request import remove_antigravity_launch_request


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("Uruchom Antigravity", ""),
        ("Uruchom anti-gravity.", ""),
        ("Proszę, uruchom mi program Antigravity", ""),
        ("Uruchom Antigravity i popraw testy", "popraw testy"),
        ("Chcę, żebyś uruchomił Antigravity. Popraw testy", "Popraw testy"),
        ("Użyj antygrawitacji, żeby poprawić testy", "poprawić testy"),
        ("Popraw testy i uruchom Antigravity", "Popraw testy"),
        ("Popraw testy za pomocą Antigravity", "Popraw testy"),
        ("Uruchom testy", "Uruchom testy"),
        ("niech Antigravity usunie ramkę", "niech Antigravity usunie ramkę"),
        ("Uruchom Claude", "Uruchom Claude"),
    ],
)
def test_removes_only_antigravity_launch_request(command: str, expected: str) -> None:
    assert remove_antigravity_launch_request(command) == expected
