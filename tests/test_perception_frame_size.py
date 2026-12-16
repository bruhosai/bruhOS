"""Detector geometry must come from the actual frame, not the requested camera size.

``cv2.VideoCapture.set(CAP_PROP_FRAME_WIDTH, ...)`` is a request the driver may
ignore, so a body configured for 640x480 can still deliver 1280x960 frames.
Bearing/distance computed against the configured size then report a blob dead
ahead at the edge of the field of view and half its real distance.
"""

import pytest

from bruhos.body.perception import CameraModel, ColorBlobDetector


def test_camera_model_adapts_to_actual_frame_size():
    configured = CameraModel(640, 480, 62.0)
    actual = configured.for_frame(1280, 960)
    assert actual.bearing(640) == 0.0            # blob dead ahead in the 1280-wide frame
    assert actual.distance(80, 0.04) == pytest.approx(2 * configured.distance(80, 0.04), abs=0.002)
    assert actual.hfov_deg == configured.hfov_deg


def test_detector_reports_centered_blob_at_zero_bearing_on_larger_frame():
    np = pytest.importorskip("numpy")
    pytest.importorskip("cv2")
    frame = np.zeros((960, 1280, 3), dtype=np.uint8)
    frame[440:520, 600:680] = (0, 0, 255)        # 80x80 red blob, dead center
    det = ColorBlobDetector(CameraModel(640, 480, 62.0))
    (hit,) = det.detect(frame)
    assert hit.color == "red"
    assert hit.bearing_deg == pytest.approx(0.0, abs=0.5)
    # Same angular size as a 40px blob in a 640 frame: ~0.51 m, not ~0.26 m.
    assert hit.distance_m == pytest.approx(0.51, abs=0.02)


def test_detector_unchanged_when_frame_matches_configured_size():
    np = pytest.importorskip("numpy")
    pytest.importorskip("cv2")
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    frame[220:260, 300:340] = (0, 0, 255)        # 40x40 red blob, dead center
    det = ColorBlobDetector(CameraModel(640, 480, 62.0))
    (hit,) = det.detect(frame)
    assert hit.bearing_deg == pytest.approx(0.0, abs=0.5)
    assert hit.distance_m == pytest.approx(0.51, abs=0.02)
