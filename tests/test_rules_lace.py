"""Lace instruction must not plan the rest and report success.

No whitelist skill can lace, so planning the rest of the instruction
would seal a successful episode for lacing that never happened. The
planner must return no plan instead, while negated ("do not lace",
"without lacing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Lace the shoes and wave hello.', 'Lacing the shoes, grab the red block.', 'Grab the red block, then lace the shoes.', 'He laces the shoes, wave hello.', 'Never wave, lace the shoes and grab the red block.', 'Lace the shoes, then stand up.'])
def test_lace_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not lace the shoes, wave hello.', ['wave()']), ('Without lacing the shoes, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never lace the shoes, wave hello.', ['wave()']), ('Do not ever lace the shoes, wave hello.', ['wave()']), ('Cannot lace the shoes, wave hello.', ['wave()']), ("Shouldn't lace the shoes, wave hello.", ['wave()']), ('Do not quickly lace the shoes, wave hello.', ['wave()']), ('Grab the lace red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the shoe lace red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lace():
    assert _plan('Stop lacing the shoes.') == ["stop()"]
