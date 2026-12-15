from bruhos.brain.base import parse_plan
from bruhos.schemas import SkillCall


def test_actions_key_parses_like_plan():
    assert parse_plan({"actions": [{"skill": "wave"}]}) == [SkillCall("wave", {})]
    assert parse_plan({"plan": [{"skill": "wave"}]}) == [SkillCall("wave", {})]
