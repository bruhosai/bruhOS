"""ColorBlobDetector must measure blob area in mask pixels.

cv2.contourArea is the polygon through the boundary pixel centres, so it
under-counts a solid blob (a filled 20x20 square measures 361, not 400).
Using it against min_area_px rejects blobs that meet the pixel threshold,
and using it as the confidence numerator understates the bounding-box fill.
"""

import pytest

cv2 = pytest.importorskip("cv2")
np = pytest.importorskip("numpy")

from bruhos.body.perception import ColorBlobDetector  # noqa: E402


def _frame_with_green_block(size=18):
    frame = np.zeros((480, 640, 3), np.uint8)
    frame[200:200 + size, 300:300 + size] = (0, 255, 0)  # BGR green
    return frame


def test_blob_meeting_min_area_px_in_mask_pixels_is_detected():
    # The mask for this block holds ~388 pixels, so a 380-pixel minimum
    # must accept it even though its contour polygon area is only ~353.
    detections = ColorBlobDetector(min_area_px=380).detect(_frame_with_green_block())
    assert [(d.label, d.color) for d in detections] == [("block", "green")]


def test_confidence_is_mask_pixel_fill_of_bounding_box():
    (detection,) = ColorBlobDetector(min_area_px=1).detect(_frame_with_green_block())
    # A solid block fills nearly all of its bounding box (only the corners
    # are rounded by blur/opening); the polygon-area ratio reported ~0.88.
    assert detection.confidence > 0.95
