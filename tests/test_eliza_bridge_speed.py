"""Walk speed must be validated against the bridge range (1..4) before use.

On base, ``int(walk.get("speed", 2))`` forwarded 0/-5/999 to ``walk.set``,
silently coerced ``True`` to 1 and truncated 2.9 to 2, and crashed with an
unclear error on NaN/inf.
"""

import math

import pytest

from bruhos.body.eliza_bridge import ElizaBridgeBody, _walk_speed


@pytest.mark.parametrize("speed", [1, 2, 3, 4, 2.0])
def test_valid_walk_speeds(speed):
    assert _walk_speed(speed) == int(speed)


@pytest.mark.parametrize(
    "speed", [0, -5, 5, 999, True, False, 2.9, math.nan, math.inf, -math.inf, "2", None]
)
def test_invalid_walk_speeds_rejected(speed):
    with pytest.raises(ValueError, match="walk speed must be an integer in 1..4"):
        _walk_speed(speed)


def test_invalid_speed_rejected_before_connecting():
    # Validation happens in __init__ before _connect(), so no bridge is needed.
    with pytest.raises(ValueError, match="walk speed"):
        ElizaBridgeBody({"body": {"url": "ws://127.0.0.1:1"}, "walk": {"speed": 999}})
