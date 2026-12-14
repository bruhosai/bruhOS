"""Blob ranging must not depend on how the block is rotated.

``ColorBlobDetector`` ranged a blob by ``max(w, h)`` of its bounding rect.
For a square block that is the side when axis-aligned but the diagonal
(sqrt(2) x side) when rotated 45 degrees, so the same block at the same
distance was reported ~24% nearer just for being turned -- enough for
``walk_toward`` to stop outside grab reach. The contour area of the face
is rotation-invariant, so range from ``sqrt(area)`` instead; that leaves
the axis-aligned calibration unchanged.
"""

import pytest


def _detector():
    from bruhos.body.perception import CameraModel, ColorBlobDetector

    return ColorBlobDetector(CameraModel(640, 480, 62.0))


def test_rotated_block_ranges_like_axis_aligned_block():
    np = pytest.importorskip("numpy")
    cv2 = pytest.importorskip("cv2")
    det = _detector()

    aligned = np.zeros((480, 640, 3), dtype=np.uint8)
    aligned[220:260, 300:340] = (0, 0, 255)          # 40x40 red square, centred
    (hit_aligned,) = det.detect(aligned)

    rotated = np.zeros((480, 640, 3), dtype=np.uint8)
    diamond = np.array([[320, 212], [348, 240], [320, 268], [292, 240]])
    cv2.fillPoly(rotated, [diamond], (0, 0, 255))    # same square, turned 45 degrees
    (hit_rotated,) = det.detect(rotated)

    assert hit_aligned.distance_m == pytest.approx(0.51, abs=0.03)
    assert hit_rotated.distance_m == pytest.approx(hit_aligned.distance_m, abs=0.03)


def test_yawed_block_silhouette_ranges_like_axis_aligned_block():
    np = pytest.importorskip("numpy")
    cv2 = pytest.importorskip("cv2")
    det = _detector()

    aligned = np.zeros((480, 640, 3), dtype=np.uint8)
    aligned[220:260, 300:340] = (0, 0, 255)
    (hit_aligned,) = det.detect(aligned)

    yawed = np.zeros((480, 640, 3), dtype=np.uint8)
    # Cube turned 45 degrees about the vertical axis: silhouette widens to
    # ~sqrt(2) x side while its height stays one side.
    hexagon = np.array([[300, 220], [340, 220], [348, 240],
                        [340, 260], [300, 260], [292, 240]])
    cv2.fillPoly(yawed, [hexagon], (0, 0, 255))
    (hit_yawed,) = det.detect(yawed)

    # Two faces are visible when yawed, so the silhouette area genuinely
    # grows a little; ranging must still land near the aligned reading
    # (max(w, h) reported 0.37 m here, sqrt(area) reports ~0.47 m).
    assert hit_yawed.distance_m == pytest.approx(hit_aligned.distance_m, abs=0.06)
