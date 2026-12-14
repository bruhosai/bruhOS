"""ColorBlobDetector's minimum blob area must scale with the captured frame size.

``min_area_px`` is tuned at the default 640x480. At a fixed field of view a block's
pixel area scales with frame area, so the same block is 100 px at 320x240 and was
rejected by the absolute 300 px floor, while angularly tiny 400 px noise passed at
1280x960. cv2 is stubbed (the vision extra is not a dev dependency); the stub keeps
the mask/contour arithmetic real via numpy.
"""

import sys
import types

import numpy as np
import pytest

from bruhos.body.perception import ColorBlobDetector


@pytest.fixture
def fake_cv2(monkeypatch):
    cv2 = types.ModuleType("cv2")
    cv2.COLOR_BGR2HSV = 1
    cv2.MORPH_OPEN = 2
    cv2.RETR_EXTERNAL = 3
    cv2.CHAIN_APPROX_SIMPLE = 4
    cv2.GaussianBlur = lambda frame, kernel, sigma: frame
    cv2.cvtColor = lambda frame, code: frame
    cv2.inRange = lambda hsv, lo, hi: hsv[:, :, 0].copy()
    cv2.morphologyEx = lambda mask, op, kernel: mask

    def find_contours(mask, mode, method):
        ys, xs = np.nonzero(mask)
        if len(xs) == 0:
            return [], None
        return [np.array([[xs.min(), ys.min()], [xs.max(), ys.max()]])], None

    cv2.findContours = find_contours
    cv2.contourArea = lambda c: float((c[1][0] - c[0][0] + 1) * (c[1][1] - c[0][1] + 1))
    cv2.boundingRect = lambda c: (int(c[0][0]), int(c[0][1]),
                                  int(c[1][0] - c[0][0] + 1), int(c[1][1] - c[0][1] + 1))
    monkeypatch.setitem(sys.modules, "cv2", cv2)
    return cv2


def _frame(width, height, blob):
    frame = np.zeros((height, width, 3), np.uint8)
    frame[10:10 + blob, 10:10 + blob, 0] = 255
    return frame


def _detector():
    return ColorBlobDetector(hsv={"red": [((0, 0, 0), (255, 255, 255))]})


def test_same_block_detected_at_lower_resolution(fake_cv2):
    # 20x20 at 640x480, the same angular block is 10x10 at 320x240.
    assert len(_detector().detect(_frame(640, 480, 20))) == 1
    assert len(_detector().detect(_frame(320, 240, 10))) == 1


def test_tiny_noise_rejected_at_higher_resolution(fake_cv2):
    # 20x20 is a real block at 640x480 but angularly tiny noise at 1280x960,
    # where the same block occupies 40x40.
    assert len(_detector().detect(_frame(1280, 960, 20))) == 0
    assert len(_detector().detect(_frame(1280, 960, 40))) == 1


def test_reference_resolution_threshold_unchanged(fake_cv2):
    assert len(_detector().detect(_frame(640, 480, 10))) == 0   # 100 px < 300
    assert len(_detector().detect(_frame(640, 480, 20))) == 1   # 400 px > 300
