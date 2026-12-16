"""Blend instruction must not plan the rest and report success.

No whitelist skill can blend, so planning the rest of the instruction
would seal a successful episode for blending that never happened. The
planner must return no plan instead, while negated ("do not blend",
"without blending") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Blend the smoothie and wave hello.', 'Blending the smoothie, grab the red block.', 'Grab the red block, then blend the smoothie.', 'He blends the smoothie, wave hello.', 'Never wave, blend the smoothie and grab the red block.', 'Blend the smoothie, then stand up.'])
def test_blend_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not blend the smoothie, wave hello.', ['wave()']), ('Without blending the smoothie, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never blend the smoothie, wave hello.', ['wave()']), ('Do not ever blend the smoothie, wave hello.', ['wave()']), ('Cannot blend the smoothie, wave hello.', ['wave()']), ("Shouldn't blend the smoothie, wave hello.", ['wave()']), ('Do not quickly blend the smoothie, wave hello.', ['wave()']), ('Grab the blended red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blend():
    assert _plan('Stop blending the smoothie.') == ["stop()"]
