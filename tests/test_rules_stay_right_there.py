import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text, holding=None):
    return RulesPlanner().plan(
        text, Observation(t=0.0, frame=0, holding=holding)
    )


@pytest.mark.parametrize(
    "text",
    [
        "Stay right there.",
        "Please stay right there.",
        "Can you stay right there?",
        "Stay right there now.",
        "Stay right there, please.",
    ],
)
def test_stay_right_there_stops(text):
    assert _plan(text) == [("stop", {})]
    assert _plan(text) == _plan("Freeze.")
    assert _plan(text) == _plan("Stop.")


def test_stay_right_there_episode_stops():
    episode = Runtime(SimBody(), RulesPlanner()).run("Stay right there.")
    assert episode.success is True
    assert episode.end_reason == "stopped"
    assert episode.plan == ["stop"]


@pytest.mark.parametrize(
    "text",
    ["Stay.", "Stayed right there.", "Are you right there?"],
)
def test_stay_right_there_lookalikes_unchanged(text):
    assert _plan(text) == []
