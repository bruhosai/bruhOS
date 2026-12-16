"""LineDetector must read one connected dark region, not average all dark pixels.

cv2 is an optional extra (``vision``) and is not installed in CI, so these
tests install a small fake cv2 implementing just cvtColor / threshold /
moments / connectedComponentsWithStats over plain lists.
"""

import sys
import types

import pytest

from bruhos.body.perception import LineDetector

W, H = 200, 100  # bottom band = last 25 rows; minimum line size = 2 * W = 400 px


class FakeFrame:
    def __init__(self, rows):
        self._rows = rows
        self.shape = (len(rows), len(rows[0]), 3)

    def __getitem__(self, key):
        rows, _cols = key
        return self._rows[rows]


def frame(rects):
    """Light floor (200) with dark rects (x0, x1, y0, y1) in frame coordinates."""
    rows = [[200] * W for _ in range(H)]
    for x0, x1, y0, y1 in rects:
        for y in range(y0, y1):
            for x in range(x0, x1):
                rows[y][x] = 0
    return FakeFrame(rows)


def fake_cv2():
    cv2 = types.ModuleType("cv2")
    cv2.COLOR_BGR2GRAY = 6
    cv2.THRESH_BINARY_INV = 1
    cv2.CC_STAT_AREA = 4
    cv2.cvtColor = lambda rows, _code: rows
    cv2.threshold = lambda roi, t, maxval, _type: (
        t,
        [[maxval if px <= t else 0 for px in row] for row in roi],
    )

    def moments(mask):
        pts = [(x, y) for y, row in enumerate(mask) for x, v in enumerate(row) if v]
        m00 = 255 * len(pts)
        return {"m00": m00, "m10": 255 * sum(x for x, _ in pts)}

    def connected_components(mask, connectivity=8):
        h, w = len(mask), len(mask[0])
        labels = [[0] * w for _ in range(h)]
        stats, centroids = [[0, 0, w, h, 0]], [(0.0, 0.0)]
        for y in range(h):
            for x in range(w):
                if not mask[y][x] or labels[y][x]:
                    continue
                label = len(stats)
                stack, pts = [(y, x)], []
                labels[y][x] = label
                while stack:
                    cy, cx = stack.pop()
                    pts.append((cx, cy))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and mask[ny][nx] and not labels[ny][nx]:
                                labels[ny][nx] = label
                                stack.append((ny, nx))
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                stats.append([min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, len(pts)])
                centroids.append((sum(xs) / len(pts), sum(ys) / len(pts)))
        stats[0][4] = sum(1 for row in mask for v in row if not v)
        return len(stats), labels, stats, centroids

    cv2.moments = moments
    cv2.connectedComponentsWithStats = connected_components
    return cv2


@pytest.fixture(autouse=True)
def _install_fake_cv2(monkeypatch):
    monkeypatch.setitem(sys.modules, "cv2", fake_cv2())


def test_disconnected_patch_does_not_drag_the_centroid():
    # Tape strip x=30..49 through the band (500 px, centroid 39.5) plus a
    # disconnected dark patch x=150..179, 10 rows tall (300 px). Averaging all
    # dark pixels reported offset -0.136 (inside follow_line's 0.2 deadband);
    # the tape alone is -0.605.
    reading = LineDetector().read(frame([(30, 50, 75, 100), (150, 180, 90, 100)]))
    assert reading.visible
    assert reading.offset == pytest.approx(-0.605)


def test_two_sub_threshold_patches_are_not_a_line():
    # Two disconnected 300 px patches: neither reaches the 400 px minimum,
    # so there is no line even though they total 600 px.
    reading = LineDetector().read(frame([(20, 50, 90, 100), (150, 180, 90, 100)]))
    assert not reading.visible
    assert reading.offset == 0.0


def test_centred_strip_still_reads_centred():
    reading = LineDetector().read(frame([(90, 110, 75, 100)]))
    assert reading.visible
    assert reading.offset == pytest.approx(-0.005)


def test_all_light_frame_has_no_line():
    reading = LineDetector().read(frame([]))
    assert not reading.visible
    assert reading.offset == 0.0
