import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody

FULL = [
    ("detect", {"target": "red_block"}),
    ("walk_toward", {"target": "red_block"}),
    ("grab", {}),
    ("walk_toward", {"target": "box"}),
    ("release", {}),
]


def _plan(instruction, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(call.skill, call.args) for call in RulesPlanner().plan(instruction, obs)]


@pytest.mark.parametrize(
    "instruction",
    [
        "Lug the red block into the box.",
        "Lug the red block in the box.",
        "Lug the red cube inside the basket.",
    ],
)
def test_lug_into_box_matches_carry(instruction):
    assert _plan(instruction) == FULL
    assert _plan(instruction) == _plan(instruction.replace("Lug", "Carry"))


def test_lug_it_into_box_while_holding():
    assert _plan("Lug it into the box.", holding="red_block") == [
        ("walk_toward", {"target": "box"}),
        ("release", {}),
    ]


def test_lug_episode_succeeds():
    ep = Runtime(SimBody(), RulesPlanner()).run("Lug the red block into the box.")
    assert ep.success
    assert "in_box:red_block" in ep.predicates


def test_lug_without_destination_has_no_plan():
    assert _plan("Lug the red block.") == []
