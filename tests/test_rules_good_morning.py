"""Time-of-day greetings wave, like hello/hi/greet already do."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return RulesPlanner().plan(text, Observation(t=0.0, frame=0), [])


@pytest.mark.parametrize("text", [
    "Good morning.",
    "Good afternoon.",
    "Good evening.",
    "Say good morning.",
])
def test_time_of_day_greeting_waves(text):
    assert [c.skill for c in _plan(text)] == ["wave"]


def test_good_morning_episode_waves_and_succeeds():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Good morning.")
    assert ep.success, ep.end_reason
    assert "wave" in body.world.events


@pytest.mark.parametrize("text", ["Good.", "Morning."])
def test_bare_good_or_morning_stays_no_plan(text):
    assert _plan(text) == []
