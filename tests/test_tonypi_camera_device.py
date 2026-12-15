import sys
import types

import pytest

import bruhos.body.tonypi as tonypi


def _body(monkeypatch, device):
    seen = []
    fake_cv2 = types.ModuleType("cv2")
    fake_cv2.CAP_PROP_FRAME_WIDTH = 3
    fake_cv2.CAP_PROP_FRAME_HEIGHT = 4

    class Cap:
        def __init__(self, dev):
            seen.append(dev)

        def set(self, *args):
            pass

        def release(self):
            pass

    fake_cv2.VideoCapture = Cap
    monkeypatch.setitem(sys.modules, "cv2", fake_cv2)
    monkeypatch.setattr(tonypi, "_load_agc", lambda path: types.SimpleNamespace())
    cfg = {"camera": {"enabled": True, "device": device}, "imu": {"enabled": False}}
    return tonypi.TonyPiBody(cfg), seen


@pytest.mark.parametrize("device", [True, "0", 1.5, -2, float("nan"), "http://example.invalid/stream"])
def test_camera_device_must_be_a_non_negative_int_index(monkeypatch, device):
    with pytest.raises(ValueError, match=r"\[camera\] device"):
        _body(monkeypatch, device)


def test_camera_device_int_index_still_opens(monkeypatch):
    _, seen = _body(monkeypatch, 2)
    assert seen == [2]
