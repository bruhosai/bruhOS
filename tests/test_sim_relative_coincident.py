"""Regression tests for World.relative() when an object sits at the robot's position (dist == 0)."""

from bruhos.sim.kinematic import SimBody, World, WorldObject


def test_coincident_object_has_zero_bearing_and_is_observable_and_grabbable():
    for heading in (0.0, 30.0, 90.0, 180.0, 270.0):
        w = World(objects=[WorldObject("block", "red", 0.5, 0.5)], x=0.5, y=0.5, heading_deg=heading)
        body = SimBody(world=w)
        dist, bearing = w.relative(w.objects[0])
        assert dist == 0.0, f"expected dist 0.0 at heading {heading}, got {dist}"
        assert bearing == 0.0, f"expected bearing 0.0 at heading {heading}, got {bearing}"
        obs = body.observe()
        assert len(obs.objects) == 1, f"expected 1 object at heading {heading}, got {len(obs.objects)}"
        assert body.act("grab") is True, f"expected grab=True at heading {heading}"
        assert w.holding is not None and w.holding.name == "red_block"


def test_coincident_object_at_30deg_passes_both_fov_and_grab_cone():
    """At 30 deg, unfixed atan2(0, 0) - 30 = -30 passes the 35-deg FOV check but misses the 20-deg grab cone."""
    w = World(objects=[WorldObject("block", "red", 0.5, 0.5)], x=0.5, y=0.5, heading_deg=30.0)
    body = SimBody(world=w)
    dist, bearing = w.relative(w.objects[0])
    assert dist == 0.0
    assert bearing == 0.0
    obs = body.observe()
    assert len(obs.objects) == 1
    assert body.act("grab") is True
    assert w.holding is not None and w.holding.name == "red_block"


def test_near_coincident_object_within_float_residue_has_zero_bearing():
    """Accumulated motion can leave an object ~1e-12 m off the robot's
    position; exact `dist == 0.0` misses that and atan2 returns an
    arbitrary bearing for a coincident object."""
    w = World(objects=[WorldObject("block", "red", 0.5 + 1e-12, 0.5)], x=0.5, y=0.5, heading_deg=30.0)
    dist, bearing = w.relative(w.objects[0])
    assert dist == 0.0
    assert bearing == 0.0


if __name__ == "__main__":
    test_coincident_object_has_zero_bearing_and_is_observable_and_grabbable()
    test_coincident_object_at_30deg_passes_both_fov_and_grab_cone()
    print("B1_TEST_PASS")
