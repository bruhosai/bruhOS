"""Transfer into the box must plan the delivery.

"Transfer the red block into the box." planned nothing at all: the
into-box branch only recognised put/place/drop/bring/move/carry/throw,
and no later branch matches transfer either, so a plain delivery
instruction was refused as out of scope.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(instruction, obs, [])]


_DELIVERY = [
    ("detect", {"target": "red_block"}),
    ("walk_toward", {"target": "red_block"}),
    ("grab", {}),
    ("walk_toward", {"target": "box"}),
    ("release", {}),
]


def test_transfer_object_into_box_plans_delivery():
    assert _plan("Transfer the red block into the box.") == _DELIVERY


def test_transfer_held_object_to_box_plans_delivery():
    assert _plan("Transfer it to the box.", holding="red_block") == [
        ("walk_toward", {"target": "box"}),
        ("release", {}),
    ]


def test_put_object_in_box_unchanged():
    assert _plan("Put the red block in the box.") == _DELIVERY
