import sys
import types

import pytest

from bruhos.body.tonypi import TonyPiBody


class _FakeCap:
    opened = True
    released = False

    def __init__(self, device):
        self.device = device

    def set(self, *args):
        return True

    def isOpened(self):
        return self.opened

    def read(self):
        return False, None

    def release(self):
        type(self).released = True


@pytest.fixture
def fake_hardware(monkeypatch):
    _FakeCap.opened = True
    _FakeCap.released = False
    cv2 = types.ModuleType("cv2")
    cv2.CAP_PROP_FRAME_WIDTH = 3
    cv2.CAP_PROP_FRAME_HEIGHT = 4
    cv2.VideoCapture = _FakeCap
    monkeypatch.setitem(sys.modules, "cv2", cv2)
    agc = types.ModuleType("ActionGroupControl")
    agc.runActionGroup = lambda *args, **kwargs: None
    monkeypatch.setitem(sys.modules, "ActionGroupControl", agc)
    return _FakeCap


def _cfg(device=0):
    return {"camera": {"enabled": True, "device": device}, "imu": {"enabled": False}}


def test_unopened_camera_fails_fast_instead_of_running_blind(fake_hardware):
    fake_hardware.opened = False
    with pytest.raises(RuntimeError, match="camera device 99 could not be opened"):
        TonyPiBody(_cfg(device=99))
    assert fake_hardware.released


def test_opened_camera_still_constructs(fake_hardware):
    body = TonyPiBody(_cfg())
    assert body.observe().objects == []
    body.close()
    assert fake_hardware.released
