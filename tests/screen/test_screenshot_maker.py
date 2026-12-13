from unittest import mock

import pytest

from talkative.screen.screenshot_maker import ScreenshotMaker

PNG_SIGNATURE = b"\x89PNG"
ALL_MONITORS = {"left": 0, "top": 0, "width": 3, "height": 1}
LEFT_MONITOR = {"left": 0, "top": 0, "width": 2, "height": 1}
RIGHT_MONITOR = {"left": 2, "top": 0, "width": 1, "height": 1}


def fake_shot(monitor: dict[str, int]) -> mock.Mock:
    size = (monitor["width"], monitor["height"])
    return mock.Mock(rgb=b"\x00" * 3 * size[0] * size[1], size=size)


def test_one_png_per_monitor(monkeypatch: pytest.MonkeyPatch) -> None:
    screen = mock.MagicMock()
    screen.__enter__.return_value = screen
    screen.monitors = [ALL_MONITORS, LEFT_MONITOR, RIGHT_MONITOR]
    screen.grab.side_effect = fake_shot
    monkeypatch.setattr("mss.mss", lambda: screen)

    screenshots = ScreenshotMaker().make_screenshot()

    assert len(screenshots) == 2
    assert all(png.startswith(PNG_SIGNATURE) for png in screenshots)
    assert [call.args[0] for call in screen.grab.call_args_list] == [LEFT_MONITOR, RIGHT_MONITOR]
