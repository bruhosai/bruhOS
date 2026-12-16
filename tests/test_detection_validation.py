import math

import pytest

from bruhos.schemas import Detection


@pytest.mark.parametrize(
    "kwargs",
    [
        {"label": ""},
        {"label": "block", "color": ""},
        {"label": "block", "bearing_deg": math.nan},
        {"label": "block", "distance_m": -0.1},
        {"label": "block", "distance_m": math.inf},
        {"label": "block", "confidence": 1.5},
        {"label": "block", "confidence": math.nan},
    ],
)
def test_detection_rejects_unusable_values(kwargs):
    with pytest.raises(ValueError, match="detection"):
        Detection(**kwargs)


def test_detection_accepts_unknown_distance():
    assert Detection("block", "red", 3.0, None, 0.5).name == "red_block"
