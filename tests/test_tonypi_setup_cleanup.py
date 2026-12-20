"""TonyPi sensor setup must not leak the camera when a later sensor fails to start."""

import sys
import types

import pytest

from bruhos.body.tonypi import TonyPiBody


def test_camera_is_released_when_imu_setup_fails(monkeypatch):
    released = []

    class FakeCapture:
        def set(self, *_args):
            return True

        def release(self):
            released.append(True)

    fake_cv2 = types.SimpleNamespace(
        VideoCapture=lambda _device: FakeCapture(),
        CAP_PROP_FRAME_WIDTH=3,
        CAP_PROP_FRAME_HEIGHT=4,
    )

    class BrokenBus:
        def __init__(self, _bus):
            raise OSError("no I2C bus")

    monkeypatch.setitem(sys.modules, "ActionGroupControl", types.SimpleNamespace())
    monkeypatch.setitem(sys.modules, "cv2", fake_cv2)
    monkeypatch.setitem(sys.modules, "smbus2", types.SimpleNamespace(SMBus=BrokenBus))

    cfg = {"camera": {"enabled": True}, "imu": {"enabled": True}}
    with pytest.raises(OSError, match="no I2C bus"):
        TonyPiBody(cfg)

    assert released == [True]
