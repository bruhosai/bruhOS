"""Rules planner: "pinpoint <object>" is a detect, like "locate <object>"."""
import pytest
from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation
def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]
@pytest.mark.parametrize("text,target", [("Pinpoint the red block.","red_block"),("Pinpoint the blue cube.","blue_block"),("Pinpoint the green ball.","green_ball")])
def test_pinpoint_a_target_detects_it(text, target):
    assert _plan(text) == [("detect", {"target": target})]
    assert _plan(text) == _plan(text.replace("Pinpoint", "Locate"))
def test_pinpoint_without_a_target_is_unchanged():
    assert _plan("Pinpoint.") == []
