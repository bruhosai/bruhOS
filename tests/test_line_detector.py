"""LineDetector coverage guard: an all-dark band is a floor, not a centred line.

cv2 is an optional extra and is not installed in CI, so these tests inject a
minimal fake cv2 that implements the exact grayscale/threshold/moments math
LineDetector relies on, over plain list-of-rows frames.
"""

import sys
import types

import pytest

from bruhos.body.perception import LineDetector


class Frame:
    def __init__(self, rows):
        self.rows = rows
        self.shape = (len(rows), len(rows[0]), 3)

    def __getitem__(self, key):
        return Frame(self.rows[key[0]])


def _fake_cv2():
    def cvt_color(frame, _code):
        return frame  # frames here are already grayscale

    def threshold(roi, thresh, maxval, _type):
        return thresh, [[maxval if px <= thresh else 0 for px in row] for row in roi.rows]

    def moments(mask):
        return {
            "m00": sum(sum(row) for row in mask),
            "m10": sum(x * v for row in mask for x, v in enumerate(row)),
        }

    return types.SimpleNamespace(
        COLOR_BGR2GRAY=6, THRESH_BINARY_INV=1,
        cvtColor=cvt_color, threshold=threshold, moments=moments,
    )


@pytest.fixture(autouse=True)
def fake_cv2(monkeypatch):
    monkeypatch.setitem(sys.modules, "cv2", _fake_cv2())


def frame(dark):
    """100x80 frame; ``dark(x)`` decides whether column x is dark."""
    return Frame([[0 if dark(x) else 255 for x in range(80)] for _ in range(100)])


def test_all_dark_floor_is_not_a_centred_line():
    reading = LineDetector().read(frame(lambda x: True))
    assert not reading.visible


def test_mostly_dark_band_is_not_a_line():
    # Light tape on a dark floor (or a shadow over the band): the dark mass is
    # the floor, and its centroid sits opposite the tape, not on a line.
    reading = LineDetector().read(frame(lambda x: not 35 <= x < 40))
    assert not reading.visible


def test_centred_tape_strip_is_visible():
    reading = LineDetector().read(frame(lambda x: 35 <= x < 45))
    assert reading.visible and abs(reading.offset) < 0.05


def test_off_centre_tape_strip_reports_its_side():
    reading = LineDetector().read(frame(lambda x: x < 10))
    assert reading.visible and reading.offset < -0.5


def test_all_light_floor_has_no_line():
    reading = LineDetector().read(frame(lambda x: False))
    assert not reading.visible
