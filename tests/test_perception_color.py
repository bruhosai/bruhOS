"""Color naming: every chromatic color the planners can ask for must be emittable."""

import pytest

from bruhos.body.perception import ColorBlobDetector, DEFAULT_HSV


def _colors_for(hsv):
    return [color for color, ranges in DEFAULT_HSV.items()
            if any(all(lo[i] <= hsv[i] <= hi[i] for i in range(3)) for lo, hi in ranges)]


@pytest.mark.parametrize("hsv,color", [
    ((0, 255, 255), "red"),
    ((19, 255, 255), "orange"),    # RGB 255,165,0
    ((30, 255, 255), "yellow"),
    ((60, 255, 255), "green"),
    ((120, 255, 255), "blue"),
    ((150, 255, 128), "purple"),   # RGB 128,0,128
])
def test_canonical_hues_map_to_exactly_one_color(hsv, color):
    assert _colors_for(hsv) == [color]


def test_orange_and_purple_blocks_are_detected():
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")
    for bgr, color in [((0, 165, 255), "orange"), ((128, 0, 128), "purple")]:
        frame = np.zeros((480, 640, 3), np.uint8)
        cv2.rectangle(frame, (300, 220), (340, 260), bgr, -1)
        assert [d.color for d in ColorBlobDetector().detect(frame)] == [color]
