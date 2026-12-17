"""Rules planner: "don't budge" is stop, like "freeze"."""
import pytest
from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation
def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]
@pytest.mark.parametrize("text", ["Don't budge.", "Please don't budge.", "Do not budge.", "Don't budge now.", "Don't budge, please."])
def test_dont_budge_plans_stop(text):
    assert _plan(text) == [("stop", {})]
    assert _plan(text) == _plan("Freeze.")
    assert _plan(text) == _plan("Stop.")
def test_bare_budge_is_unchanged():
    assert _plan("Budge.") == []
def test_didnt_budge_is_unchanged():
    assert _plan("You didn't budge.") == []
def test_why_dont_you_budge_is_unchanged():
    assert _plan("Why don't you budge?") == []
