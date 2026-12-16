import pytest

from bruhos.body.perception import LineDetector


def test_line_detector_refuses_a_band_outside_the_frame():
    for band in (0, -0.5, 1.5, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            LineDetector(band=band)
    assert LineDetector(band=1).band == 1
    assert LineDetector().band == 0.25
