from bruhos.schemas import SkillCall, parse_call
from bruhos.skills.registry import positional_args


def test_uppercase_skill_name_parses_like_lowercase():
    pos = positional_args()
    assert parse_call("Walk_Toward(red_block)", pos) == SkillCall("walk_toward", {"target": "red_block"})
    assert parse_call("STOP", pos) == SkillCall("stop", {})
    assert parse_call("Kick(foot=left)", pos) == SkillCall("kick", {"foot": "left"})
