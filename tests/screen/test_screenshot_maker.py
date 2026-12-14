import subprocess
from pathlib import Path

import pytest

from talkative.screen.screenshot_error import ScreenshotError
from talkative.screen.screenshot_maker import SCREENSHOT_COMMAND, ScreenshotMaker

PNG_SIGNATURE = b"\x89PNG"


@pytest.fixture(autouse=True)
def screenshot_directory(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr("tempfile.mkdtemp", lambda prefix: str(tmp_path))


def test_returns_path_of_saved_screenshot(monkeypatch: pytest.MonkeyPatch) -> None:
    def save_screenshot(command: list[str], check: bool, timeout: float) -> None:
        assert command[:-1] == SCREENSHOT_COMMAND
        Path(command[-1]).write_bytes(PNG_SIGNATURE)

    monkeypatch.setattr("subprocess.run", save_screenshot)

    assert ScreenshotMaker().make_screenshot().read_bytes() == PNG_SIGNATURE


@pytest.mark.parametrize(
    "failure",
    [
        FileNotFoundError("spectacle"),
        subprocess.CalledProcessError(1, "spectacle"),
        subprocess.TimeoutExpired("spectacle", 1),
    ],
)
def test_failed_program_raises(monkeypatch: pytest.MonkeyPatch, failure: Exception) -> None:
    def fail(command: list[str], check: bool, timeout: float) -> None:
        raise failure

    monkeypatch.setattr("subprocess.run", fail)

    with pytest.raises(ScreenshotError):
        ScreenshotMaker().make_screenshot()


def test_missing_file_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("subprocess.run", lambda command, check, timeout: None)

    with pytest.raises(ScreenshotError):
        ScreenshotMaker().make_screenshot()
