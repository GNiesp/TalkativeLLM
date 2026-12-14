import subprocess
import tempfile
from pathlib import Path
from typing import Final

from talkative.screen.screenshot_error import ScreenshotError

SCREENSHOT_COMMAND: Final = [
    "spectacle",
    "--new-instance",
    "--background",
    "--nonotify",
    "--fullscreen",
    "--output",
]
SCREENSHOT_TIMEOUT_S: Final = 10.0
SCREENSHOT_DIRECTORY_PREFIX: Final = "talkative-"
SCREENSHOT_FILE_NAME: Final = "screenshot.png"


class ScreenshotMaker:
    def make_screenshot(self) -> Path:
        path = Path(tempfile.mkdtemp(prefix=SCREENSHOT_DIRECTORY_PREFIX)) / SCREENSHOT_FILE_NAME
        try:
            subprocess.run([*SCREENSHOT_COMMAND, str(path)], check=True, timeout=SCREENSHOT_TIMEOUT_S)
        except (OSError, subprocess.SubprocessError) as error:
            raise ScreenshotError(f"Nie udało się zrobić zrzutu ekranu: {error}") from error
        if not path.exists():
            raise ScreenshotError("Spectacle nie zapisał zrzutu ekranu")
        return path
