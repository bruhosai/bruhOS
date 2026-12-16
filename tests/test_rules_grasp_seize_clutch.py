import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    return RulesPlanner().plan(text, Observation(t=0.0, frame=0), [])


@pytest.mark.parametrize(
    ("text", "target"),
    [
        ("Grasp the red block.", "red_block"),
        ("Seize the blue block.", "blue_block"),
        ("Clutch the yellow ball.", "yellow_ball"),
        ("Please grasp the green cube.", "green_block"),
    ],
)
def test_grasp_synonyms_plan_a_pickup(text, target):
    plan = _plan(text)
    assert [call.skill for call in plan] == ["walk_toward", "grab"]
    assert plan[0].args == {"target": target}
    assert plan[1].args == {}


@pytest.mark.parametrize("text", ["Grasp it.", "Seize the moment.", "Clutch your pearls."])
def test_grasp_synonyms_without_a_known_target_still_return_no_plan(text):
    assert _plan(text) == []
