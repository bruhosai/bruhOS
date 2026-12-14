"""A blob truncated by the frame edge must not report a centre-biased bearing.

The detector ranges a square face from ``max(w, h)``, so for a block half out
of frame the height still gives the true apparent size -- but the old centre
``x + w / 2`` used only the visible sliver, pulling the bearing toward 0.
"""
import pytest

from bruhos.body.perception import CameraModel, ColorBlobDetector, blob_center_x


def test_right_edge_truncated_blob_centre_extrapolated():
    # 160px square face, only the leftmost 40px visible at the right edge of a
    # 640px frame: true centre is 40px beyond the edge.
    assert blob_center_x(600, 40, 160, 640) == 680
    cam = CameraModel()
    assert round(cam.bearing(680), 2) == -34.06
    # The uncorrected visible-sliver centre understated the bearing by ~4.7 deg.
    assert round(cam.bearing(600 + 40 / 2), 2) == -29.39


def test_left_edge_truncated_blob_centre_extrapolated():
    assert blob_center_x(0, 40, 160, 640) == -40
    assert round(CameraModel().bearing(-40), 2) == 34.06


def test_fully_visible_blob_unchanged():
    assert blob_center_x(280, 80, 80, 640) == 320
    assert blob_center_x(100, 40, 160, 640) == 120  # tall but not touching an edge
    assert blob_center_x(600, 40, 40, 640) == 620   # at edge, no truncation evidenced


def test_detector_reports_extrapolated_bearing_at_edge():
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")
    frame = np.zeros((480, 640, 3), np.uint8)
    frame[160:320, 600:640] = (0, 0, 255)  # red, 40px wide x 160px tall at right edge
    dets = ColorBlobDetector().detect(frame)
    red = next(d for d in dets if d.color == "red")
    assert red.bearing_deg == pytest.approx(-34.06, abs=1.5)
    assert red.distance_m == pytest.approx(0.133, abs=0.01)
