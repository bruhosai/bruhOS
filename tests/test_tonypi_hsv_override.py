"""A partial [perception.hsv] table tunes one color; it must not drop the others."""

import sys
import types

from bruhos.body.perception import DEFAULT_HSV
from bruhos.body.tonypi import TonyPiBody


def _detector(monkeypatch, cfg):
    cv2 = types.ModuleType("cv2")
    cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT = 3, 4
    cv2.VideoCapture = lambda dev: types.SimpleNamespace(
        set=lambda *a: None, read=lambda: (False, None), release=lambda: None)
    monkeypatch.setitem(sys.modules, "cv2", cv2)
    body = TonyPiBody.__new__(TonyPiBody)
    body._setup_sensors({"camera": {"enabled": True}, "imu": {"enabled": False}, **cfg})
    return body.detector


def test_partial_hsv_override_keeps_other_default_colors(monkeypatch):
    red = [[[0, 100, 50], [10, 255, 255]]]
    det = _detector(monkeypatch, {"perception": {"hsv": {"red": red}}})
    assert det.hsv["red"] == red
    for color in ("green", "blue", "yellow"):
        assert det.hsv[color] == DEFAULT_HSV[color]


def test_hsv_override_can_add_and_disable_colors(monkeypatch):
    det = _detector(monkeypatch, {"perception": {"hsv": {"purple": [[[130, 80, 60], [160, 255, 255]]],
                                                          "yellow": []}}})
    assert set(det.hsv) == set(DEFAULT_HSV) | {"purple"}
    assert det.hsv["yellow"] == []


def test_no_hsv_config_keeps_defaults(monkeypatch):
    det = _detector(monkeypatch, {})
    assert det.hsv == DEFAULT_HSV
