"""Rules planner: "what is in front of you" is a scan, like "what do you see".

On the base planner the scan branch knew "what do you see" and "look
around" but not the equally ordinary "what is in front of you", so the
instruction fell through every branch and returned no plan at all.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "What is in front of you?",
    "Tell me what is in front of you.",
    "Please tell me what is in front of you.",
    "Can you tell me what is in front of you?",
])
def test_what_is_in_front_of_you_plans_the_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")


def test_episode_reports_what_is_in_front():
    ep = Runtime(SimBody(), RulesPlanner()).run("What is in front of you?")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["detect"]


def test_look_at_a_target_is_unchanged():
    assert _plan("Look at the red block.") == [("look_at", {"target": "red_block"})]


def test_past_tense_is_unchanged():
    # Whole-phrase matching only: the past tense stays no plan, as before.
    assert _plan("What was in front of you?") == []


def test_in_front_of_a_named_object_is_unchanged():
    # Asking about another object is not the bare scan phrase.
    assert _plan("What is in front of the red block?") == []
