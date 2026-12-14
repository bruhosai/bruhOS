"""RulesPlanner must plan delivery for natural box phrasings, not only
'in/into/inside/to (the) box'."""
from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def _delivery(obj, box="box"):
    return [("detect", {"target": obj}), ("walk_toward", {"target": obj}),
            ("grab", {}), ("walk_toward", {"target": box}), ("release", {})]


def test_indefinite_article_destination():
    assert _plan("Put the red block in a box") == _delivery("red_block")
    assert _plan("Put the red block into a basket") == _delivery("red_block")
    assert _plan("Move the green cube to a bin") == _delivery("green_block")


def test_coloured_destination_keeps_colour():
    assert _plan("Put the red block in the blue box") == _delivery("red_block", "blue_box")
    assert _plan("Place the ball in an orange bin") == _delivery("ball", "orange_box")


def test_inside_of_and_demonstrative():
    assert _plan("Put the red block inside of the box") == _delivery("red_block")
    assert _plan("Put the red block in that box") == _delivery("red_block")


def test_holding_delivery_to_indefinite_box():
    assert _plan("Put it in a box", holding="red_block") == [
        ("walk_toward", {"target": "box"}), ("release", {})]


def test_plain_destination_unchanged():
    assert _plan("Put the red block in the box") == _delivery("red_block")
    assert _plan("Put the red block on the table") == []
