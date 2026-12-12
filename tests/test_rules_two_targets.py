import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody

OBS = Observation(t=0.0, frame=0)


@pytest.mark.parametrize("instruction", [
    "Pick up the red block and the blue block.",
    "Put the red block and the blue block in the box.",
    "Look at the red block and the blue block.",
])
def test_two_named_targets_get_no_plan(instruction):
    # The planner can only act on one target; planning for the first and
    # reporting success would silently drop the second half.
    assert RulesPlanner().plan(instruction, OBS, []) == []


def test_two_targets_episode_does_not_report_success():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Pick up the red block and the blue block.")
    assert not ep.success
    assert ep.end_reason == "no plan for instruction"
    assert body.world.holding is None


@pytest.mark.parametrize("instruction,skills", [
    ("Pick up the red block.", ["walk_toward", "grab"]),
    ("Put the red block in the box.", ["detect", "walk_toward", "grab", "walk_toward", "release"]),
    ("Pick up the red block and put it in the box.",
     ["detect", "walk_toward", "grab", "walk_toward", "release"]),
    ("Wave hello.", ["wave"]),
])
def test_single_target_still_plans(instruction, skills):
    plan = RulesPlanner().plan(instruction, OBS, [])
    assert [c.skill for c in plan] == skills
