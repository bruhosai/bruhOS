from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(instruction):
    return [c.skill for c in RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), [])]


def test_welcome_and_hail_wave_like_hello():
    assert _skills("hello") == ["wave"]
    assert _skills("welcome") == ["wave"]
    assert _skills("hail") == ["wave"]
