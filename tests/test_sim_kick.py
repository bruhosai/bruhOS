import math

from bruhos.sim.kinematic import SimBody, World, WorldObject


def _body_with_ball(bearing_deg: float, dist_m: float = 0.12) -> SimBody:
    r = math.radians(bearing_deg)
    ball = WorldObject("ball", "yellow", dist_m * math.cos(r), dist_m * math.sin(r))
    return SimBody(World(objects=[ball]))


def test_kick_only_connects_with_a_ball_on_the_kicking_foot_side():
    # Bearing + is left (see schemas/obs.py): a right-foot shot must not connect
    # with a ball well to the left, and vice versa. The gesture itself still
    # runs (kick:<foot> event); only the contact is side-aware.
    for foot, bearing in (("right", 25.0), ("left", -25.0)):
        body = _body_with_ball(bearing)
        assert body.act(f"kick_{foot}")
        assert body.world.events == [f"kick:{foot}"]


def test_kick_connects_on_its_own_side_and_dead_ahead():
    for foot, bearing in (("left", 25.0), ("right", -25.0), ("left", 0.0), ("right", 0.0)):
        body = _body_with_ball(bearing)
        assert body.act(f"kick_{foot}")
        assert f"kicked:yellow_ball" in body.world.events


def test_kick_skips_a_nearer_ball_on_the_wrong_side():
    near_right = WorldObject("ball", "yellow", 0.10, -0.04)
    far_left = WorldObject("ball", "red", 0.12, 0.04)
    body = SimBody(World(objects=[near_right, far_left]))
    assert body.act("kick_left")
    assert "kicked:red_ball" in body.world.events
    assert "kicked:yellow_ball" not in body.world.events
