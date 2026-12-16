import pytest

from bruhos.body.perception import CameraModel


def test_camera_model_refuses_a_field_of_view_that_inverts_or_breaks_bearing():
    for hfov in (0, 180, 270, -62, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            CameraModel(hfov_deg=hfov)
    for width in (0, -640):
        with pytest.raises(ValueError):
            CameraModel(width=width)
    assert CameraModel().focal_px > 0
    assert CameraModel(hfov_deg=179).bearing(480) < 0
