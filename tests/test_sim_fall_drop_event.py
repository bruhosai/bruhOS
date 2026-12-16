from bruhos.sim.kinematic import SimBody, World, WorldObject


def _body(falls_at):
    world = World(objects=[WorldObject("block", "red", 0.08, 0.0)])
    return SimBody(world, falls_at=falls_at)


def test_fall_while_holding_records_drop_event():
    body = _body(falls_at={1})
    assert body.act("grab")
    assert body.act("forward")  # injected fall drops the held block
    assert body.world.fallen and body.world.holding is None
    assert body.world.events == ["grab:red_block", "fell", "drop:red_block"]


def test_fall_with_empty_hand_records_no_drop_event():
    body = _body(falls_at={1})
    assert body.act("forward")
    assert body.world.fallen
    assert body.world.events == ["fell"]
