"""Saute instruction must not plan the rest and report success.

No whitelist skill can saute, so planning the rest of the instruction
would seal a successful episode for sauteing that never happened. The
planner must return no plan instead, while negated ("do not saute",
"without sauteing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Saute the onions and wave hello.', 'Sauteing the onions, grab the red block.', 'Grab the red block, then saute the onions.', 'He sautes the onions, wave hello.', 'Never wave, saute the onions and grab the red block.', 'Saute the onions, then stand up.', 'Sauté the onions and wave hello.', 'Sautéing the onions, grab the red block.', 'Sautéed the onions, wave hello.'])
def test_saute_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not saute the onions, wave hello.', ['wave()']), ('Without sauteing the onions, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never saute the onions, wave hello.', ['wave()']), ('Do not ever saute the onions, wave hello.', ['wave()']), ('Cannot saute the onions, wave hello.', ['wave()']), ("Shouldn't saute the onions, wave hello.", ['wave()']), ('Do not quickly saute the onions, wave hello.', ['wave()']), ('Do not sauté the onions, wave hello.', ['wave()']), ('Grab the red block near the saute bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_saute():
    assert _plan('Stop sauteing the onions.') == ["stop()"]
