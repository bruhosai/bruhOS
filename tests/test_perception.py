"""ColorBlobDetector reports every blob of a color, not only the largest."""
import sys
import types

from bruhos.body.perception import ColorBlobDetector


class _Mask:
    shape = (480, 640)

    def __ior__(self, other):
        return self


class _Frame:
    shape = (480, 640, 3)


def _fake_cv2_numpy(monkeypatch, contours):
    cv2 = types.SimpleNamespace(
        COLOR_BGR2HSV=0, MORPH_OPEN=0, RETR_EXTERNAL=0, CHAIN_APPROX_SIMPLE=0,
        GaussianBlur=lambda frame, k, s: frame,
        cvtColor=lambda frame, code: _Mask(),
        inRange=lambda hsv, lo, hi: _Mask(),
        morphologyEx=lambda mask, op, kernel: mask,
        findContours=lambda mask, mode, method: (contours, None),
        contourArea=lambda c: c[0],
        boundingRect=lambda c: c[1],
    )
    np = types.SimpleNamespace(
        uint8="uint8",
        zeros=lambda shape, dtype: _Mask(),
        array=lambda v: v,
        ones=lambda shape, dtype: None,
    )
    monkeypatch.setitem(sys.modules, "cv2", cv2)
    monkeypatch.setitem(sys.modules, "numpy", np)


def test_two_blocks_of_one_color_are_two_detections(monkeypatch):
    contours = [(900, (10, 10, 30, 30)), (400, (200, 10, 20, 20)),
                (100, (300, 10, 10, 10))]  # last is under min_area_px
    _fake_cv2_numpy(monkeypatch, contours)
    detector = ColorBlobDetector(hsv={"red": [((0, 120, 70), (10, 255, 255))]})
    dets = detector.detect(_Frame())
    assert [(d.color, d.label) for d in dets] == [("red", "block"), ("red", "block")]
    assert dets[0].bearing_deg != dets[1].bearing_deg
