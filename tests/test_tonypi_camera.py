"""TonyPi camera setup: an enabled camera that cannot open must fail loudly."""

import sys
import types

import pytest

from bruhos.body.tonypi import TonyPiBody


def _fake_cv2(monkeypatch, opened):
    caps = []

    class Cap:
        def __init__(self, device):
            self.device = device
            self.released = False
            caps.append(self)

        def isOpened(self):
            return opened

        def set(self, *args):
            return True

        def release(self):
            self.released = True

    fake = types.ModuleType("cv2")
    fake.CAP_PROP_FRAME_WIDTH = 3
    fake.CAP_PROP_FRAME_HEIGHT = 4
    fake.VideoCapture = Cap
    monkeypatch.setitem(sys.modules, "cv2", fake)
    return caps


def _cfg(device=99):
    return {"camera": {"enabled": True, "device": device, "width": 640, "height": 480},
            "imu": {"enabled": False}}


def test_unopened_camera_raises_and_releases(monkeypatch):
    caps = _fake_cv2(monkeypatch, opened=False)
    body = object.__new__(TonyPiBody)
    with pytest.raises(RuntimeError, match=r"camera device 99 could not be opened"):
        body._setup_sensors(_cfg())
    assert caps[0].released
    assert body.cap is None


def test_opened_camera_sets_up_detector(monkeypatch):
    _fake_cv2(monkeypatch, opened=True)
    body = object.__new__(TonyPiBody)
    body._setup_sensors(_cfg(device=0))
    assert body.cap is not None
    assert body.detector is not None
    assert body.line is not None
