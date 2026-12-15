"""LineDetector offset must reflect the tape nearest the robot.

A diagonal line crossing the bottom band averages to a centred whole-band
centroid even when it reaches the bottom row far off to one side, so
follow_line (deadband 0.2) drove forward instead of turning toward it.
cv2 is an optional extra and absent in CI, so a minimal fake stands in for
the three calls LineDetector.read makes.
"""
import sys
import types

import pytest


@pytest.fixture()
def line_detector(monkeypatch):
    cv2 = types.ModuleType("cv2")
    cv2.COLOR_BGR2GRAY = 6
    cv2.THRESH_BINARY_INV = 1
    cv2.cvtColor = lambda rows, code: [[sum(px) // 3 for px in row] for row in rows]

    def threshold(roi, thresh, maxv, typ):
        return thresh, [[maxv if px <= thresh else 0 for px in row] for row in roi]

    def moments(mask):
        m00 = m10 = 0
        for row in mask:
            for x, v in enumerate(row):
                if v:
                    m00 += v
                    m10 += v * x
        return {"m00": float(m00), "m10": float(m10)}

    cv2.threshold = threshold
    cv2.moments = moments
    monkeypatch.setitem(sys.modules, "cv2", cv2)
    from bruhos.body.perception import LineDetector

    return LineDetector()


class _Frame:
    def __init__(self, rows):
        self.rows = rows
        self.shape = (len(rows), len(rows[0]))

    def __getitem__(self, key):
        return self.rows[key[0]]


def _frame(tape):
    """200x200 white frame; tape(r) -> centre x of 20px tape in band row r (150..199), or None."""
    rows = [[(255, 255, 255)] * 200 for _ in range(200)]
    for r in range(150, 200):
        cx = tape(r)
        if cx is not None:
            for x in range(cx - 10, cx + 10):
                rows[r][x] = (0, 0, 0)
    return _Frame(rows)


def test_diagonal_line_offset_follows_bottom_row(line_detector):
    # Centre moves 25 (top of band) -> 175 (bottom row): bottom offset +0.75.
    reading = line_detector.read(_frame(lambda r: int(25 + 150 * (r - 150) / 49)))
    assert reading.visible
    assert reading.offset > 0.2  # outside follow_line deadband: turn, don't go forward


def test_straight_centred_line_stays_centred(line_detector):
    reading = line_detector.read(_frame(lambda r: 100))
    assert reading.visible
    assert abs(reading.offset) < 0.05


def test_line_only_in_far_rows_still_reads(line_detector):
    # Tape has not reached the near rows yet: fall back to the whole band.
    reading = line_detector.read(_frame(lambda r: 160 if r < 175 else None))
    assert reading.visible
    assert reading.offset > 0.2
