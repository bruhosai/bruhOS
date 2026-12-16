import pytest

from bruhos.body.perception import LineDetector


@pytest.mark.parametrize("threshold", [-1, 255, 256, 300, True, "70", 70.5, float("nan")])
def test_line_threshold_that_cannot_separate_tape_from_floor_is_rejected(threshold):
    with pytest.raises(ValueError, match="line threshold"):
        LineDetector(threshold=threshold)


@pytest.mark.parametrize("threshold", [0, 70, 254])
def test_usable_line_thresholds_still_construct(threshold):
    assert LineDetector(threshold=threshold).threshold == threshold
