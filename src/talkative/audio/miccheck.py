import time
from typing import Final

from talkative.audio.audio_types import Frame
from talkative.audio.listener import Listener
from talkative.audio.loudness import loudness

DURATION_S: Final = 5
BAR_WIDTH: Final = 60
LOUDNESS_PER_MARK: Final = 300


def volume_bar(frame: Frame) -> str:
    marks = min(BAR_WIDTH, int(loudness(frame) / LOUDNESS_PER_MARK))
    return "#" * marks


def main() -> None:
    deadline = time.monotonic() + DURATION_S
    with Listener() as listener:
        while time.monotonic() < deadline:
            print(f"\r{volume_bar(listener.frames.get()):<{BAR_WIDTH}}", end="", flush=True)
    print()


if __name__ == "__main__":
    main()
