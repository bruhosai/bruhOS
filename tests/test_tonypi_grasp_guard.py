"""TonyPi grab/release must refuse impossible grasp-state transitions.

The sim body returns False for grab-while-holding and release-while-empty
(``bruhos/sim/kinematic.py``); the hardware body used to run the action group
and report success anyway, so the grab skill's "hand full" failure branch was
unreachable on hardware. Stdlib only: a fake ActionGroupControl module stands
in for the Hiwonder SDK, and camera/IMU are disabled in config.
"""

import sys
import types


def _make_body():
    fake = types.ModuleType("ActionGroupControl")
    calls = []
    fake.runActionGroup = lambda group, **kw: calls.append(group)
    sys.modules["ActionGroupControl"] = fake
    from bruhos.body.tonypi import TonyPiBody

    cfg = {
        "body": {},
        "camera": {"enabled": False},
        "imu": {"enabled": False},
        "actions": {"grab": "grab.d6a", "release": "release.d6a"},
    }
    return TonyPiBody(cfg), calls


def test_release_with_empty_hand_refused():
    body, calls = _make_body()
    assert body.act("release") is False
    assert body.holding is None
    assert calls == []


def test_grab_with_full_hand_refused():
    body, calls = _make_body()
    assert body.act("grab") is True
    assert body.holding == "object"
    assert body.act("grab") is False
    assert body.holding == "object"
    assert calls == ["grab.d6a"]


def test_grab_release_cycle_still_works():
    body, calls = _make_body()
    assert body.act("grab") is True
    assert body.act("release") is True
    assert body.holding is None
    assert body.act("grab") is True
    assert calls == ["grab.d6a", "release.d6a", "grab.d6a"]


if __name__ == "__main__":
    test_release_with_empty_hand_refused()
    test_grab_with_full_hand_refused()
    test_grab_release_cycle_still_works()
    print("3 passed")
