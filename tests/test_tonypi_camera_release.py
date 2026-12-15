"""Camera must be released if sensor setup fails after it was opened.

TonyPiBody.__init__ opens the camera first, then sets up the IMU. If that
second step raises (missing smbus2, dead I2C bus), the constructor propagates
and the caller never receives a body object to close() -- so the
VideoCapture has to be released on the way out, or the device stays held
for the rest of the process and a retry cannot reopen it cleanly.
"""

import sys
import types

import pytest

import bruhos.body.imu as imu_mod
from bruhos.body.tonypi import TonyPiBody


def _install_fakes(monkeypatch, released):
    class FakeCap:
        def __init__(self, dev):
            self.dev = dev

        def set(self, prop, value):
            return True

        def release(self):
            released.append(self.dev)

    cv2 = types.ModuleType("cv2")
    cv2.VideoCapture = FakeCap
    cv2.CAP_PROP_FRAME_WIDTH = 3
    cv2.CAP_PROP_FRAME_HEIGHT = 4
    monkeypatch.setitem(sys.modules, "cv2", cv2)
    sdk = types.ModuleType("ActionGroupControl")
    monkeypatch.setitem(sys.modules, "ActionGroupControl", sdk)


def _cfg(imu_enabled):
    return {
        "body": {},
        "camera": {"enabled": True, "device": 0, "width": 640, "height": 480},
        "imu": {"enabled": imu_enabled},
    }


def test_camera_released_when_later_sensor_setup_fails(monkeypatch):
    released = []
    _install_fakes(monkeypatch, released)

    def boom(*args, **kwargs):
        raise OSError("i2c bus missing")

    monkeypatch.setattr(imu_mod, "MPU6050", boom)
    with pytest.raises(OSError, match="i2c bus missing"):
        TonyPiBody(_cfg(imu_enabled=True))
    assert released == [0]


def test_camera_still_released_by_close_on_success(monkeypatch):
    released = []
    _install_fakes(monkeypatch, released)
    body = TonyPiBody(_cfg(imu_enabled=False))
    assert released == []
    body.close()
    assert released == [0]
