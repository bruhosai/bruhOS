"""CameraModel dimension validation."""

import pytest

from bruhos.body.perception import CameraModel


@pytest.mark.parametrize("width,height", [(0, 480), (-640, 480), (640, 0), (640, -480),
                                          (True, 480), ("640", 480), (640.5, 480)])
def test_camera_model_rejects_bad_dimensions(width, height):
    with pytest.raises(ValueError, match="positive integer"):
        CameraModel(width, height)


def test_camera_model_accepts_valid_dimensions():
    model = CameraModel(640.0, 480)
    assert (model.width, model.height) == (640, 480)
    assert model.bearing(320) == 0.0
    assert model.distance(40, 0.04) > 0
