import sys
import types

import bruhos.body.tonypi as tonypi


def _body(monkeypatch, cfg):
    cv2 = types.ModuleType("cv2")
    cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT = 3, 4

    class Cap:
        def set(self, *args):
            pass

        def read(self):
            return False, None

        def release(self):
            pass

    cv2.VideoCapture = lambda device: Cap()
    monkeypatch.setitem(sys.modules, "cv2", cv2)
    monkeypatch.setattr(tonypi, "_load_agc", lambda path: object())
    return tonypi.TonyPiBody({"camera": {"enabled": True}, "imu": {"enabled": False}, **cfg})


def test_perception_calibration_from_config_reaches_detectors(monkeypatch):
    body = _body(monkeypatch, {"perception": {"size_m": 0.08, "min_area_px": 50, "label": "cube",
                                              "threshold": 120, "band": 0.5}})
    assert (body.detector.size_m, body.detector.min_area_px, body.detector.label) == (0.08, 50, "cube")
    assert (body.line.threshold, body.line.band) == (120, 0.5)


def test_perception_defaults_unchanged_without_section(monkeypatch):
    body = _body(monkeypatch, {})
    assert (body.detector.size_m, body.detector.min_area_px, body.detector.label) == (0.04, 300, "block")
    assert (body.line.threshold, body.line.band) == (70, 0.25)
