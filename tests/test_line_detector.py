"""A narrow tape line running ahead must read as visible.

The visibility floor was two full dark rows (``255 * w * 2``), but a tape
strip ahead of the robot is vertical in the frame: its dark-pixel count
scales with the band height, not the frame width. An 8 px strip in a
640x480 frame (960 dark pixels in the 120-row band, floor 1280) read as
no line at all, so ``follow_line`` reported the line lost while centred
on it.
"""

import pytest

cv2 = pytest.importorskip("cv2")  # noqa: F401  (vision extra)
np = pytest.importorskip("numpy")

from bruhos.body.perception import LineDetector  # noqa: E402


def _frame(strip=None, blob=None):
    frame = np.full((480, 640, 3), 255, np.uint8)
    if strip:
        frame[:, strip[0]:strip[1]] = 0
    if blob:
        frame[blob[0]:blob[1], blob[2]:blob[3]] = 0
    return frame


def test_narrow_centred_tape_strip_is_visible():
    reading = LineDetector().read(_frame(strip=(316, 324)))
    assert reading.visible
    assert abs(reading.offset) < 0.01


def test_narrow_off_centre_tape_strip_reports_its_offset():
    reading = LineDetector().read(_frame(strip=(476, 484)))
    assert reading.visible
    assert reading.offset == pytest.approx(0.498, abs=0.01)


def test_small_dark_blob_in_the_band_is_not_a_line():
    assert not LineDetector().read(_frame(blob=(400, 420, 310, 330))).visible


def test_wide_strip_and_blank_floor_unchanged():
    assert LineDetector().read(_frame(strip=(300, 340))).visible
    assert not LineDetector().read(_frame()).visible
