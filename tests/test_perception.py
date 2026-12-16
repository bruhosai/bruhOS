"""Empty-frame handling for the camera detectors (need the vision extra)."""
import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("cv2")

from bruhos.body.perception import ColorBlobDetector, LineDetector


def test_color_blob_detector_tolerates_empty_frame():
    det = ColorBlobDetector()
    assert det.detect(None) == []
    assert det.detect(np.zeros((0, 0, 3), np.uint8)) == []


def test_line_detector_tolerates_empty_frame():
    line = LineDetector()
    assert line.read(None).visible is False
    assert line.read(np.zeros((0, 0, 3), np.uint8)).visible is False


def test_real_frames_still_detected():
    frame = np.zeros((480, 640, 3), np.uint8)
    frame[215:265, 295:345] = (0, 0, 255)  # red block, centre
    hits = ColorBlobDetector().detect(frame)
    assert len(hits) == 1 and hits[0].color == "red"
    floor = np.full((480, 640, 3), 255, np.uint8)
    floor[:, 310:330] = 0  # dark tape stripe
    assert LineDetector().read(floor).visible is True
