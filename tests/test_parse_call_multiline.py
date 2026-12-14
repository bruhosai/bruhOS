"""Shorthand skill calls may wrap their argument list across lines.

``parse_call`` already tolerates whitespace before/after the call, between
the skill name and ``(``, and around ``=`` (each comma-separated part is
stripped). A newline *inside* the parentheses was the one exception: the
argument group ``(.*)`` does not match ``\\n`` without ``re.DOTALL``, so a
brain emitting ``walk_toward(\\nred_block)`` as a shorthand plan item had the
whole plan rejected as unparseable instead of walking to the block.
"""

from bruhos.brain.base import parse_plan
from bruhos.schemas import SkillCall, parse_call
from bruhos.skills import validate
from bruhos.skills.registry import positional_args


def test_positional_arg_on_its_own_line():
    pos = positional_args()
    assert parse_call("walk_toward(\nred_block)", pos) == SkillCall(
        "walk_toward", {"target": "red_block"})


def test_kwargs_wrapped_across_lines():
    pos = positional_args()
    call = parse_call("walk_toward(\n target=red_block,\n stop_distance_m=0.2\n)", pos)
    assert validate(call).args == {"target": "red_block", "stop_distance_m": 0.2}


def test_crlf_inside_parentheses():
    pos = positional_args()
    assert parse_call("kick(\r\n foot = left \r\n)", pos) == SkillCall(
        "kick", {"foot": "left"})


def test_multiline_shorthand_through_parse_plan():
    plan = parse_plan(["wave", "follow_line(\n20\n)"])
    assert plan == [SkillCall("wave", {}), SkillCall("follow_line", {"steps": 20})]
    assert validate(plan[1]).args == {"steps": 20}
