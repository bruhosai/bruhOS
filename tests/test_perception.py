import pytest

cv2 = pytest.importorskip("cv2")
np = pytest.importorskip("numpy")

from bruhos.body.perception import ColorBlobDetector, LineDetector


def _red_block_bgr():
    frame = np.full((480, 640, 3), 255, np.uint8)
    frame[190:290, 270:370] = (0, 0, 255)  # red in BGR
    return frame


def test_blob_detector_accepts_normalized_float_frame():
    # ML pipelines commonly hand over float32 frames scaled to 0..1; OpenCV's
    # float HSV uses H 0..360 / S,V 0..1, so the uint8 HSV ranges never match.
    frame = (_red_block_bgr() / 255.0).astype(np.float32)
    hits = ColorBlobDetector().detect(frame)
    assert [h.color for h in hits] == ["red"]


def test_blob_detector_grayscale_frame_reports_no_colour():
    gray = np.full((480, 640), 255, np.uint8)
    gray[190:290, 270:370] = 0
    assert ColorBlobDetector().detect(gray) == []


def test_line_detector_accepts_grayscale_frame():
    gray = np.full((480, 640), 255, np.uint8)
    gray[360:, 100:140] = 0  # dark tape, left of centre
    reading = LineDetector().read(gray)
    assert reading.visible
    assert reading.offset < -0.5


def test_line_detector_accepts_normalized_float_frame():
    frame = np.full((480, 640, 3), 1.0, np.float32)
    frame[360:, 100:140] = 0.0
    reading = LineDetector().read(frame)
    assert reading.visible and reading.offset < -0.5
