import sys
from unittest import mock

import pytest

sounddevice = mock.MagicMock()
faster_whisper = mock.MagicMock()
sys.modules["sounddevice"] = sounddevice
sys.modules["faster_whisper"] = faster_whisper


@pytest.fixture(autouse=True)
def fresh_fakes() -> None:
    sounddevice.reset_mock(side_effect=True)
    faster_whisper.reset_mock(side_effect=True, return_value=True)
