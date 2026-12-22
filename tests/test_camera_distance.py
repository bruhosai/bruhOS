"""Regression tests for CameraModel.distance() bounds and finiteness validation."""

import math

import pytest

from bruhos.body.perception import CameraModel


@pytest.mark.parametrize("size_px,size_m", [
    (float("inf"), 0.04),
    (float("-inf"), 0.04),
    (float("nan"), 0.04),
    (100.0, 0.0),
    (100.0, -0.04),
    (100.0, float("nan")),
    (100.0, float("inf")),
    (100.0, float("-inf")),
    (1e-308, 0.04),
    (True, 0.04),
    (100.0, True),
    (False, 0.04),
    (100.0, False),
    (0.0, 0.04),
    (-10.0, 0.04),
])
def test_camera_distance_returns_none_for_invalid_or_non_finite_inputs(size_px, size_m):
    cam = CameraModel()
    assert cam.distance(size_px, size_m) is None


def test_camera_distance_preserves_valid_positive_measurements():
    cam = CameraModel(width=640, height=480, hfov_deg=62.0)
    expected = round(0.04 * cam.focal_px / 80.0, 3)
    result = cam.distance(80.0, 0.04)
    assert result == expected
    assert isinstance(result, float) and math.isfinite(result) and result > 0
