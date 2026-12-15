"""TonyPi camera capture must not queue stale frames between observe() calls."""

import sys
import types

from bruhos.body.tonypi import TonyPiBody


class _FakeCap:
    def __init__(self, device):
        self.device = device
        self.set_calls = []

    def set(self, prop, value):
        self.set_calls.append((prop, value))
        return True

    def isOpened(self):
        return True

    def read(self):
        return False, None

    def release(self):
        pass


def _body(monkeypatch):
    cv2 = types.ModuleType("cv2")
    cv2.VideoCapture = _FakeCap
    cv2.CAP_PROP_FRAME_WIDTH = 3
    cv2.CAP_PROP_FRAME_HEIGHT = 4
    cv2.CAP_PROP_BUFFERSIZE = 38
    monkeypatch.setitem(sys.modules, "cv2", cv2)
    monkeypatch.setitem(sys.modules, "ActionGroupControl", types.ModuleType("ActionGroupControl"))
    cfg = {"camera": {"enabled": True, "device": 0, "width": 640, "height": 480},
           "imu": {"enabled": False}}
    return TonyPiBody(cfg), cv2


def test_camera_buffer_is_bounded_to_the_newest_frame(monkeypatch):
    body, cv2 = _body(monkeypatch)
    assert (cv2.CAP_PROP_BUFFERSIZE, 1) in body.cap.set_calls


def test_buffer_bound_is_set_after_the_frame_size(monkeypatch):
    # A format change can reset capture properties on some backends, so the
    # buffer bound must be the last property applied during setup.
    body, cv2 = _body(monkeypatch)
    assert body.cap.set_calls == [
        (cv2.CAP_PROP_FRAME_WIDTH, 640),
        (cv2.CAP_PROP_FRAME_HEIGHT, 480),
        (cv2.CAP_PROP_BUFFERSIZE, 1),
    ]
