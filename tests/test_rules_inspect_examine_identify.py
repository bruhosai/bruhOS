import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    return RulesPlanner().plan(text, Observation(t=0.0, frame=0), [])


@pytest.mark.parametrize(
    "text",
    ["Inspect the red block.", "Examine the blue box.", "Please inspect the yellow ball."],
)
def test_inspect_and_examine_face_the_named_target(text):
    plan = _plan(text)
    assert [call.skill for call in plan] == ["look_at"]
    assert plan[0].args["target"].endswith(("_block", "box", "_ball"))


def test_identify_scans_for_the_named_target():
    plan = _plan("Identify the green block.")
    assert [call.skill for call in plan] == ["detect"]
    assert plan[0].args == {"target": "green_block"}


@pytest.mark.parametrize("text", ["Inspect it.", "Examine the room.", "Identify yourself."])
def test_inspect_verbs_without_a_known_target_still_return_no_plan(text):
    assert _plan(text) == []
