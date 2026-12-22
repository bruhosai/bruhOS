"""parse_call must reject malformed, unclosed, or mismatched quotes instead of stripping them silently."""

import pytest

from bruhos.schemas import SkillCall, parse_call
from bruhos.skills.registry import positional_args


def test_parse_call_accepts_matched_quotes():
    pos = positional_args()
    assert parse_call('walk_toward("red_block")', pos) == SkillCall("walk_toward", {"target": "red_block"})
    assert parse_call("walk_toward('red_block')", pos) == SkillCall("walk_toward", {"target": "red_block"})
    assert parse_call("kick(foot='left')", pos) == SkillCall("kick", {"foot": "left"})
    assert parse_call('kick(foot="right")', pos) == SkillCall("kick", {"foot": "right"})
    assert parse_call('walk_toward("bob\'s_block")', pos) == SkillCall("walk_toward", {"target": "bob's_block"})


@pytest.mark.parametrize("bad", [
    'walk_toward("red_block)',
    "walk_toward('red_block)",
    'walk_toward("red_block\')',
    "walk_toward('red_block\")",
    'walk_toward(red_block")',
    "walk_toward(red_block')",
    'walk_toward(")',
    "walk_toward(')",
    'walk_toward(target="red_block" extra)',
    'walk_toward("red_block" "blue_block")',
    'kick(foot="left)',
])
def test_parse_call_rejects_malformed_quotes(bad):
    pos = positional_args()
    with pytest.raises(ValueError, match="malformed quotes"):
        parse_call(bad, pos)
