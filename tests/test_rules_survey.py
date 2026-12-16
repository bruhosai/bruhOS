import pytest

from bruhos.body.sim import SimBody
from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation


def _plan(instruction):
    calls = RulesPlanner().plan(instruction, Observation(t=0.0, frame=0), [])
    return [(call.skill, call.args) for call in calls]


@pytest.mark.parametrize(
    "instruction",
    [
        "Survey the room.",
        "Survey your surroundings.",
        "Survey the area.",
        "Survey around.",
    ],
)
def test_survey_plans_a_detect_like_scan(instruction):
    assert _plan(instruction) == [("detect", {})]
    assert _plan(instruction) == _plan("Scan the room.")


def test_survey_episode_succeeds_with_a_detect_plan():
    episode = Runtime(SimBody(), RulesPlanner()).run("Survey the room.")
    assert episode.success
    assert [call.skill for call in episode.plan] == ["detect"]


def test_surveyed_is_not_a_scan():
    assert _plan("Surveyed the room.") == []
