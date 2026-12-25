"""Regression tests for World.relative() when an object sits at the robot's position (dist == 0)."""

from bruhos.sim.kinematic import SimBody, World, WorldObject


def test_coincident_object_has_zero_bearing_and_is_observable_and_grabbable():
    for heading in (0.0, 90.0, 180.0, 270.0):
        w = World(objects=[WorldObject("block", "red", 0.5, 0.5)], x=0.5, y=0.5, heading_deg=heading)
        body = SimBody(world=w)
        dist, bearing = w.relative(w.objects[0])
        assert dist == 0.0, f"expected dist 0.0 at heading {heading}, got {dist}"
        assert bearing == 0.0, f"expected bearing 0.0 at heading {heading}, got {bearing}"
        obs = body.observe()
        assert len(obs.objects) == 1, f"expected 1 object at heading {heading}, got {len(obs.objects)}"
        assert body.act("grab") is True, f"expected grab=True at heading {heading}"
        assert w.holding is not None and w.holding.name == "red_block"


if __name__ == "__main__":
    test_coincident_object_has_zero_bearing_and_is_observable_and_grabbable()
    print("B1_TEST_PASS")
