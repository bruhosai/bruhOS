"""parse_plan must accept already-parsed SkillCalls and iterable containers.

``Planner.plan`` returns ``list[SkillCall]``, so a reasoner wrapper that already
emits SkillCalls (or streams sub-steps from a generator) is speaking the same
contract — but parse_plan rejected both: a SkillCall item failed
``SkillCall.from_dict`` ("not a skill call: SkillCall(...)") and a generator
failed the ``isinstance(items, list)`` check.
"""

import pytest

from bruhos.brain import IntegrationError, parse_plan
from bruhos.schemas import SkillCall


def test_already_parsed_skill_calls_pass_through():
    plan = parse_plan([SkillCall("wave"), "kick(foot=left)",
                       {"skill": "stop", "args": {}}])
    assert [(c.skill, c.args) for c in plan] == [
        ("wave", {}), ("kick", {"foot": "left"}), ("stop", {})]


def test_skill_call_args_are_copied_not_aliased():
    call = SkillCall("walk_toward", {"target": "box"})
    plan = parse_plan([call])
    plan[0].args["target"] = "ball"
    assert call.args["target"] == "box"


def test_generator_of_sub_steps():
    plan = parse_plan(s for s in ["wave", {"skill": "stop", "args": {}}])
    assert [c.skill for c in plan] == ["wave", "stop"]
    plan = parse_plan({"plan": (s for s in ["wave"])})
    assert [c.skill for c in plan] == ["wave"]


def test_generator_joint_chunk_is_still_rejected():
    with pytest.raises(IntegrationError):
        parse_plan(x for x in [[0.1] * 16])
    with pytest.raises(IntegrationError):
        parse_plan(x for x in [0.1, 0.2])


@pytest.mark.parametrize("bad", [{"plan": "wave"}, {"plan": {"skill": "wave"}}, "wave", 42, None])
def test_bare_string_or_dict_plan_is_still_an_error(bad):
    # A string/dict plan value must never be iterated by character/key.
    with pytest.raises(ValueError):
        parse_plan(bad)


@pytest.mark.parametrize("bad", [SkillCall(123, {}),
                                 SkillCall("walk_toward", [("target", "box")])])
def test_malformed_skill_call_is_rejected_like_the_dict_form(bad):
    # The already-parsed path must not skip from_dict's validation.
    with pytest.raises(ValueError):
        parse_plan([bad])
