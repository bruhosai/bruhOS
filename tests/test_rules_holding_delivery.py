"""Putting the object already in hand into the box must deliver it.

Failing-test-first for a reproduced defect: on base, with ``red_block``
already held, "Put the red block in the box." planned
detect/walk_toward/grab/walk_toward/release. The grab step can only fail
("hand full"), so the delivery the instruction asked for never happened
even though the robot was already carrying the named object. The planner
already special-cases "put it in the box" while holding; naming the held
object must take the same direct delivery path.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(instruction, obs, [])]


def test_put_held_object_in_box_delivers_it():
    assert _plan("Put the red block in the box.", holding="red_block") == [
        ("walk_toward", {"target": "box"}),
        ("release", {}),
    ]


def test_put_held_object_named_by_color_or_noun_delivers_it():
    for instruction in ("Put the red one in the box.", "Put the block in the box."):
        assert _plan(instruction, holding="red_block") == [
            ("walk_toward", {"target": "box"}),
            ("release", {}),
        ]


def test_put_object_not_held_still_fetches_it():
    assert _plan("Put the red block in the box.") == [
        ("detect", {"target": "red_block"}),
        ("walk_toward", {"target": "red_block"}),
        ("grab", {}),
        ("walk_toward", {"target": "box"}),
        ("release", {}),
    ]
