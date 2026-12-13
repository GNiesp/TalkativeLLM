import sys
from unittest import mock

import pytest

sounddevice = mock.MagicMock()
sys.modules["sounddevice"] = sounddevice


@pytest.fixture(autouse=True)
def fresh_fakes() -> None:
    sounddevice.reset_mock(side_effect=True)
