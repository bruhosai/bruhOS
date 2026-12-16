from bruhos.sim.kinematic import SimBody, World, WorldObject


def _body(heading_deg: float) -> SimBody:
    world = World(objects=[WorldObject("block", "red", 0.0, 0.0)], heading_deg=heading_deg)
    return SimBody(world)


def test_zero_range_object_is_visible_at_any_heading():
    for heading in (0.0, 90.0, 180.0, 270.0):
        obs = _body(heading).observe()
        assert [o.name for o in obs.objects] == ["red_block"], heading
        assert obs.objects[0].distance_m == 0.0
        assert obs.objects[0].bearing_deg == 0.0


def test_zero_range_object_is_grabbable_at_any_heading():
    body = _body(90.0)
    assert body.act("grab")
    assert body.world.holding is not None
