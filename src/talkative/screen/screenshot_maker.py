from typing import Final

import mss
import mss.tools

EACH_MONITOR: Final = slice(1, None)


class ScreenshotMaker:
    def make_screenshot(self) -> list[bytes]:
        with mss.mss() as screen:
            return [self._grab_png(screen, monitor) for monitor in screen.monitors[EACH_MONITOR]]

    def _grab_png(self, screen: mss.base.MSSBase, monitor: dict[str, int]) -> bytes:
        shot = screen.grab(monitor)
        png = mss.tools.to_png(shot.rgb, shot.size)
        assert png is not None
        return png
