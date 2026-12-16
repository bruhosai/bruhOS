"""Shine instruction must not plan the rest and report success.

No whitelist skill can shine, so planning the rest of the instruction
would seal a successful episode for shining that never happened. The
planner must return no plan instead, while negated ("do not shine",
"without shining") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shine the shoes and wave hello.', 'Shining the shoes, grab the red block.', 'Grab the red block, then shine the shoes.', 'He shines the shoes, wave hello.', 'Never wave, shine the shoes and grab the red block.', 'Shine the shoes, then stand up.'])
def test_shine_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shine the shoes, wave hello.', ['wave()']), ('Without shining the shoes, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shine the shoes, wave hello.', ['wave()']), ('Do not ever shine the shoes, wave hello.', ['wave()']), ('Cannot shine the shoes, wave hello.', ['wave()']), ("Shouldn't shine the shoes, wave hello.", ['wave()']), ('Do not quickly shine the shoes, wave hello.', ['wave()']), ('Grab the red block near the shine on the floor.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shine():
    assert _plan('Stop shining the shoes.') == ["stop()"]
