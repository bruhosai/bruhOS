"""ColorBlobDetector geometry config fails at construction, not mid-walk."""

import math

import pytest

from bruhos.body.perception import ColorBlobDetector


@pytest.mark.parametrize("size_m", [0, -0.04, math.nan, math.inf, True, "0.04"])
def test_detector_rejects_unusable_size_m(size_m):
    with pytest.raises(ValueError, match="size_m"):
        ColorBlobDetector(size_m=size_m)


@pytest.mark.parametrize("min_area_px", [-1, math.nan, 1.5, True])
def test_detector_rejects_unusable_min_area_px(min_area_px):
    with pytest.raises(ValueError, match="min_area_px"):
        ColorBlobDetector(min_area_px=min_area_px)


@pytest.mark.parametrize("label", ["", "   ", None, 3])
def test_detector_rejects_blank_label(label):
    with pytest.raises(ValueError, match="label"):
        ColorBlobDetector(label=label)


def test_detector_accepts_default_and_calibrated_config():
    ColorBlobDetector()
    ColorBlobDetector(label="ball", size_m=0.07, min_area_px=0)
