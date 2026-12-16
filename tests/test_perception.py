"""ColorBlobDetector must report every same-color blob, not only the largest.

Failing-test-first for a reproduced defect: with two red blocks in frame (contour
areas 5000 and 1200, both above ``min_area_px``), ``detect()`` returned a single
``red_block`` — the second block was invisible to the planner, so a request for it
(or ``Observation.find`` picking the nearer of the two) could never succeed on
hardware even though the sim reports every object. cv2/numpy are vision extras and
absent in CI, so both are stubbed with contour tuples ``(area, x, y, w, h)``.
"""

import sys
import types

from bruhos.body.perception import ColorBlobDetector


class _Mask:
    shape = (480, 640)

    def __ior__(self, other):
        return self


class _Frame:
    shape = (480, 640, 3)


def _stub_vision(monkeypatch, contours):
    np = types.ModuleType("numpy")
    np.uint8 = "uint8"
    np.zeros = lambda shape, dtype=None: _Mask()
    np.ones = lambda shape, dtype=None: None
    np.array = lambda x: x

    cv2 = types.ModuleType("cv2")
    cv2.COLOR_BGR2HSV = 1
    cv2.MORPH_OPEN = 2
    cv2.RETR_EXTERNAL = 3
    cv2.CHAIN_APPROX_SIMPLE = 4
    cv2.GaussianBlur = lambda frame, ksize, sigma: frame
    cv2.cvtColor = lambda frame, code: frame
    cv2.inRange = lambda hsv, lo, hi: _Mask()
    cv2.morphologyEx = lambda mask, op, kernel: mask
    cv2.findContours = lambda mask, mode, method: (list(contours), None)
    cv2.contourArea = lambda c: c[0]
    cv2.boundingRect = lambda c: c[1:]

    monkeypatch.setitem(sys.modules, "numpy", np)
    monkeypatch.setitem(sys.modules, "cv2", cv2)


def _detector():
    return ColorBlobDetector(hsv={"red": [((0, 120, 70), (10, 255, 255))]})


def test_detect_reports_every_same_color_block_largest_first(monkeypatch):
    # Big block right of centre, smaller block left, plus sub-threshold noise.
    _stub_vision(monkeypatch, [(1200.0, 100, 200, 40, 40),
                               (5000.0, 400, 200, 80, 80),
                               (50.0, 0, 0, 10, 10)])
    out = _detector().detect(_Frame())
    assert [d.name for d in out] == ["red_block", "red_block"]
    assert out[0].bearing_deg < 0 < out[1].bearing_deg  # largest (right) first, then left
    assert out[0].distance_m < out[1].distance_m


def test_detect_still_ignores_blobs_below_min_area(monkeypatch):
    _stub_vision(monkeypatch, [(299.0, 100, 200, 20, 20)])
    assert _detector().detect(_Frame()) == []
