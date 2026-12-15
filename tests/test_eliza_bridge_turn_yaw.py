import math

import pytest

from bruhos.body.eliza_bridge import ElizaBridgeBody, _walk_turn_yaw


@pytest.mark.parametrize("value,expected", [(5.0, 5.0), (10, 10.0), (0.5, 0.5)])
def test_turn_yaw_within_bridge_range(value, expected):
    assert _walk_turn_yaw(value) == expected


@pytest.mark.parametrize("value", [10.5, 50, 999, 0, -5.0, math.inf, -math.inf, math.nan,
                                   True, "5", None])
def test_turn_yaw_outside_bridge_range_rejected(value):
    with pytest.raises(ValueError, match="turn_yaw"):
        _walk_turn_yaw(value)


def test_bad_turn_yaw_rejected_before_connecting():
    cfg = {"body": {"url": "ws://127.0.0.1:1"}, "walk": {"turn_yaw": 50}}
    with pytest.raises(ValueError, match="turn_yaw"):
        ElizaBridgeBody(cfg)
