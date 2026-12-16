"""CameraModel intrinsics validation: impossible calibration must fail fast.

Regression: hfov_deg >= 180 made focal_px <= 0, flipping bearing sign and
returning distance <= 0, so walk_toward reported "reached" without moving.
"""

import math

import pytest

from bruhos.body.perception import CameraModel


@pytest.mark.parametrize("hfov_deg", [0.0, -62.0, 180.0, 200.0, 360.0,
                                      math.nan, math.inf, "62"])
def test_invalid_hfov_rejected(hfov_deg):
    with pytest.raises(ValueError, match="hfov_deg"):
        CameraModel(hfov_deg=hfov_deg)


@pytest.mark.parametrize("kwargs", [{"width": 0}, {"width": -640},
                                    {"height": 0}, {"height": -480},
                                    {"width": math.nan}, {"height": math.inf},
                                    {"width": True}, {"width": "640"}])
def test_invalid_frame_size_rejected(kwargs):
    with pytest.raises(ValueError, match="camera (width|height)"):
        CameraModel(**kwargs)


def test_valid_intrinsics_unchanged():
    cam = CameraModel(640, 480, 62.0)
    assert cam.focal_px == pytest.approx(532.57, abs=0.01)
    # Blob centre right of frame centre => negative (right) bearing.
    assert cam.bearing(480) == pytest.approx(-16.72, abs=0.01)
    assert cam.distance(40, 0.04) == pytest.approx(0.533, abs=0.001)
