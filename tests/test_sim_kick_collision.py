"""A kicked ball must collide with solid tabletop objects, not tunnel through them."""
import math

from bruhos.sim.kinematic import SimBody, World, WorldObject


def _kick(*objects):
    ball = WorldObject("ball", "yellow", 0.10, 0.0)
    body = SimBody(World(objects=[ball, *objects]))
    assert body.act("kick_right")
    return ball, body


def test_kicked_ball_stops_before_box_in_its_path():
    ball, _ = _kick(WorldObject("box", None, 0.60, 0.0))
    assert math.isclose(ball.x, 0.56)  # box centre minus its 0.04 m footprint
    assert ball.y == 0.0


def test_kicked_ball_does_not_land_inside_object_at_full_distance():
    ball, _ = _kick(WorldObject("block", "red", 1.10, 0.0))
    assert math.isclose(ball.x, 1.06)


def test_kicked_ball_travels_full_distance_when_path_is_clear():
    ball, _ = _kick(WorldObject("block", "red", 0.60, 0.10))  # beside the path
    assert math.isclose(ball.x, 1.10)
    assert ball.y == 0.0


def test_held_and_in_box_objects_do_not_block_the_ball():
    held = WorldObject("block", "red", 0.60, 0.0)
    boxed = WorldObject("block", "blue", 0.80, 0.0, in_box=True)
    ball = WorldObject("ball", "yellow", 0.10, 0.0)
    body = SimBody(World(objects=[ball, held, boxed]))
    body.world.holding = held
    assert body.act("kick_right")
    assert math.isclose(ball.x, 1.10)
