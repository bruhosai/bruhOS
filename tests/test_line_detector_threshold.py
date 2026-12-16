import pytest

from bruhos.body.perception import LineDetector


@pytest.mark.parametrize("threshold", [0, 70, 255, 70.0])
def test_valid_thresholds_accepted(threshold):
    assert LineDetector(threshold=threshold).threshold == int(threshold)


@pytest.mark.parametrize("threshold", [-1, 256, 700, 70.5, float("nan"), float("inf"), True, "70"])
def test_out_of_range_thresholds_rejected(threshold):
    # >255 would mark a blank floor as a centred line; <0 would hide a real one.
    with pytest.raises(ValueError, match="0..255"):
        LineDetector(threshold=threshold)
