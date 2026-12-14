"""The default detector calibration must see the colours planners can name."""

from bruhos.body.perception import DEFAULT_HSV
from bruhos.brain.adapters.rules import COLORS


def test_default_hsv_covers_chromatic_planner_colors():
    # Black/white are achromatic (no hue to threshold on); every other colour
    # the rules planner can put in a target must be detectable on the robot.
    assert COLORS - {"black", "white"} <= DEFAULT_HSV.keys()


def test_orange_and_purple_hues_are_covered():
    # Representative OpenCV hues: orange ~30 degrees -> H 15, purple ~300 -> H 150.
    for color, hue in (("orange", 15), ("purple", 150)):
        assert any(lo[0] <= hue <= hi[0] for lo, hi in DEFAULT_HSV[color]), color


def test_default_hue_ranges_do_not_overlap():
    intervals = sorted((lo[0], hi[0]) for ranges in DEFAULT_HSV.values() for lo, hi in ranges)
    for (_, prev_hi), (lo, _) in zip(intervals, intervals[1:]):
        assert prev_hi < lo
