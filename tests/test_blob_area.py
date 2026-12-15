"""Blob area must be filled pixels, not polygon area through pixel centres.

On base, ``ColorBlobDetector`` gated on ``cv2.contourArea`` against
``min_area_px`` and reported ``contourArea / (w * h)`` as confidence. A solid
18x18 blob (324 px, above the 300 px minimum) has contourArea 289 and was
rejected; a solid 40x40 blob reported confidence 0.951 instead of 1.0.
"""

from bruhos.body.perception import _contour_filled_px


def _rect(x, y, w, h):
    # OpenCV contour vertices are boundary pixel centres, shape (n, 1, 2).
    return [[(x, y)], [(x + w - 1, y)], [(x + w - 1, y + h - 1)], [(x, y + h - 1)]]


def test_solid_blob_area_is_its_pixel_count():
    assert _contour_filled_px(_rect(0, 0, 18, 18)) == 324
    assert _contour_filled_px(_rect(10, 20, 40, 40)) == 1600


def test_solid_blob_meets_min_area_and_full_confidence():
    area = _contour_filled_px(_rect(0, 0, 18, 18))
    assert area >= 300                      # default min_area_px
    assert min(1.0, area / (18 * 18)) == 1.0


def test_l_shaped_blob_counts_only_filled_pixels():
    # Top bar 30x10 plus left leg 10x20 below it: 300 + 200 = 500 px
    # inside a 30x30 bounding rect.
    contour = [[(0, 0)], [(29, 0)], [(29, 9)], [(9, 9)], [(9, 29)], [(0, 29)]]
    assert _contour_filled_px(contour) == 500


def test_degenerate_contours():
    assert _contour_filled_px([]) == 0.0
    assert _contour_filled_px([[(5, 5)]]) == 1.0
    assert _contour_filled_px([[(0, 0)], [(9, 0)]]) == 10.0
