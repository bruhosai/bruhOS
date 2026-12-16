"""ColorBlobDetector post-processing: overlapping HSV ranges must not double-report one blob.

cv2 is an optional ``vision`` extra, so these tests stub the handful of cv2 calls
``detect`` makes. The frame handed to the detector is already in HSV space; the stub's
``cvtColor``/blur/morphology are identities and ``findContours`` returns the bounding
box of the mask's nonzero pixels (one blob per color in these scenes).
"""

import sys
import types

import numpy as np

from bruhos.body.perception import ColorBlobDetector


def _fake_cv2():
    cv2 = types.SimpleNamespace(
        COLOR_BGR2HSV=0, MORPH_OPEN=0, RETR_EXTERNAL=0, CHAIN_APPROX_SIMPLE=0,
        GaussianBlur=lambda frame, ksize, sigma: frame,
        cvtColor=lambda frame, code: frame,
        morphologyEx=lambda mask, op, kernel: mask,
    )

    def in_range(hsv, lo, hi):
        return np.where(np.all((hsv >= lo) & (hsv <= hi), axis=2), 255, 0).astype(np.uint8)

    def find_contours(mask, mode, method):
        ys, xs = np.nonzero(mask)
        if len(xs) == 0:
            return [], None
        box = np.array([[xs.min(), ys.min()], [xs.max(), ys.min()],
                        [xs.max(), ys.max()], [xs.min(), ys.max()]])
        return [box], None

    cv2.inRange = in_range
    cv2.findContours = find_contours
    cv2.contourArea = lambda c: float((c[:, 0].max() - c[:, 0].min())
                                      * (c[:, 1].max() - c[:, 1].min()))
    cv2.boundingRect = lambda c: (int(c[:, 0].min()), int(c[:, 1].min()),
                                  int(c[:, 0].max() - c[:, 0].min() + 1),
                                  int(c[:, 1].max() - c[:, 1].min() + 1))
    return cv2


def _frame():
    frame = np.zeros((480, 640, 3), np.uint8)
    frame[200:280, 280:360] = (5, 200, 200)     # hue 5: inside both red and orange below
    frame[200:280, 60:140] = (110, 200, 200)    # a separate blue blob
    return frame


# Orange calibration overlapping red is the documented config override path
# ("Tune per lighting; override in configs/*.toml").
HSV = {
    "red": [((0, 120, 70), (10, 255, 255))],
    "orange": [((0, 120, 70), (25, 255, 255))],
    "blue": [((95, 120, 60), (130, 255, 255))],
}


def test_overlapping_ranges_report_one_blob_once(monkeypatch):
    monkeypatch.setitem(sys.modules, "cv2", _fake_cv2())
    detections = ColorBlobDetector(hsv=HSV).detect(_frame())
    assert sorted(d.color for d in detections) == ["blue", "red"]


def test_distinct_blobs_are_not_suppressed(monkeypatch):
    monkeypatch.setitem(sys.modules, "cv2", _fake_cv2())
    hsv = {"red": HSV["red"], "blue": HSV["blue"]}
    detections = ColorBlobDetector(hsv=hsv).detect(_frame())
    assert sorted(d.color for d in detections) == ["blue", "red"]
    assert len({round(d.bearing_deg) for d in detections}) == 2
