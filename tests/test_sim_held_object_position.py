"""A held object is carried by the robot, not left at its pre-grab floor position."""

from bruhos.sim.kinematic import SimBody, World, WorldObject


def _body_with_block_ahead():
    world = World(objects=[WorldObject("block", "red", 0.12, 0.0)])
    return SimBody(world), world


def test_grab_moves_held_object_to_the_robot():
    body, world = _body_with_block_ahead()
    assert body.act("grab")
    assert world.holding is not None
    assert (world.holding.x, world.holding.y) == (world.x, world.y)


def test_turning_in_place_keeps_held_object_with_the_robot():
    body, world = _body_with_block_ahead()
    assert body.act("grab")
    for _ in range(12):  # 12 x 15 degrees = facing back the way it came
        assert body.act("turn_left")
    assert world.heading_deg == 180.0
    assert world.holding is not None
    assert (world.holding.x, world.holding.y) == (world.x, world.y)


def test_forward_still_carries_held_object():
    body, world = _body_with_block_ahead()
    assert body.act("grab")
    assert body.act("forward")
    assert world.holding is not None
    assert (world.holding.x, world.holding.y) == (world.x, world.y)


def test_failed_grab_does_not_move_the_object():
    world = World(objects=[WorldObject("block", "red", 0.5, 0.0)])
    body = SimBody(world)
    assert not body.act("grab")
    assert world.holding is None
    assert (world.objects[0].x, world.objects[0].y) == (0.5, 0.0)
