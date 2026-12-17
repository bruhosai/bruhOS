"""parse_plan accepts the {"actions": [...]} envelope its guard already knows."""

import pytest

from bruhos.brain.base import IntegrationError, parse_plan


def test_actions_envelope_of_skill_objects() -> None:
    plan = parse_plan({"actions": [{"skill": "wave", "args": {}}]})
    assert [call.skill for call in plan] == ["wave"]


def test_actions_envelope_of_shorthand_strings() -> None:
    plan = parse_plan('{"actions": ["wave", "stop"]}')
    assert [call.skill for call in plan] == ["wave", "stop"]


def test_plan_and_actions_together_are_rejected() -> None:
    with pytest.raises(ValueError, match="one envelope"):
        parse_plan(
            {
                "plan": [{"skill": "wave", "args": {}}],
                "actions": [{"skill": "stop", "args": {}}],
            }
        )


def test_joint_chunk_under_actions_is_still_rejected() -> None:
    with pytest.raises(IntegrationError):
        parse_plan({"actions": [[0.1, -0.2, 0.3]]})


def test_plan_envelope_still_works() -> None:
    plan = parse_plan({"plan": [{"skill": "stop", "args": {}}]})
    assert [call.skill for call in plan] == ["stop"]
