"""A bare wait/pause/stay-still is a stop, not "no plan for instruction".

The rules planner knew stop/halt/freeze but not the other words a person
actually says to a robot that should not move: "Wait.", "Pause.",
"Stay still." all fell through every branch and returned [], so the episode
ended as a failure instead of a halt. No skill can wait, so the faithful
plan is the stop skill. The match is exact (modulo please/now): an
instruction that names a condition ("wait for the red block") or another
action ("pause and wave") must not be hijacked into a lone stop.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text):
    obs = Observation(t=0.0, frame=0)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("instruction", [
    "Wait.",
    "wait",
    "Please wait.",
    "Wait now.",
    "Pause.",
    "Hold on.",
    "Stay.",
    "Stay there.",
    "Stay still.",
    "Stand still.",
    "Hold still.",
])
def test_bare_wait_pause_plans_stop(instruction):
    assert _plan(instruction) == [("stop", {})]


@pytest.mark.parametrize("instruction", [
    "Wait for the red block.",
    "Wait until the box is empty.",
    "Pause and wave.",
    "Wait and pick up the red block.",
])
def test_conditional_or_compound_wait_is_not_a_lone_stop(instruction):
    assert _plan(instruction) != [("stop", {})]


def test_wait_episode_ends_stopped_not_no_plan():
    ep = Runtime(SimBody(), RulesPlanner()).run("Wait.")
    assert ep.success is True
    assert ep.end_reason == "stopped"
    assert [c["skill"] for c in ep.plan] == ["stop"]
