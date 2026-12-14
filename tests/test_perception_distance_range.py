"""Detector distance_m must be range to the object, not forward depth.

Apparent size gives depth along the optical axis (Z). Sim and bridge
detections report Euclidean distance, and Observation.find picks the
nearest hit by distance_m, so an off-axis blob must be corrected by
1/cos(bearing) or it looks nearer than a truly closer centred object.
"""

import math

import pytest

from bruhos.body.perception import CameraModel
from bruhos.schemas import Observation


def test_distance_is_range_not_forward_depth():
    cam = CameraModel()
    assert cam.distance(80, 0.04) == 0.266
    assert cam.distance(80, 0.04, bearing_deg=27.73) == pytest.approx(0.301, abs=0.001)
    assert cam.distance(80, 0.04, bearing_deg=-27.73) == pytest.approx(0.301, abs=0.001)
    assert cam.distance(0, 0.04, bearing_deg=27.73) is None


def test_off_axis_blob_does_not_look_nearest():
    cv2 = pytest.importorskip("cv2")  # noqa: F841
    np = pytest.importorskip("numpy")
    from bruhos.body.perception import ColorBlobDetector

    frame = np.full((480, 640, 3), 255, np.uint8)
    frame[200:280, 560:640] = (0, 0, 255)   # red, 80px at cx=600, bearing -27.73
    frame[202:278, 282:358] = (255, 0, 0)   # blue, 76px centred, range 0.28
    detections = ColorBlobDetector().detect(frame)
    by_color = {d.color: d for d in detections}
    assert by_color["red"].distance_m == pytest.approx(0.301, abs=0.002)
    assert by_color["blue"].distance_m == pytest.approx(0.28, abs=0.002)
    obs = Observation(t=0.0, frame=1, objects=detections)
    assert obs.find("block").color == "blue"
    assert math.isclose(by_color["red"].bearing_deg, -27.73, abs_tol=0.1)
