"""Crochet instruction must not plan the rest and report success.

No whitelist skill can crochet, so planning the rest of the instruction
would seal a successful episode for crocheting that never happened. The
planner must return no plan instead, while negated ("do not crochet",
"without crocheting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crochet the scarf and wave hello.', 'Crocheting the scarf, grab the red block.', 'Grab the red block, then crochet the scarf.', 'He crochets the scarf, wave hello.', 'Never wave, crochet the scarf and grab the red block.', 'Crochet the scarf, then stand up.'])
def test_crochet_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crochet the scarf, wave hello.', ['wave()']), ('Without crocheting the scarf, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crochet the scarf, wave hello.', ['wave()']), ('Do not ever crochet the scarf, wave hello.', ['wave()']), ('Cannot crochet the scarf, wave hello.', ['wave()']), ("Shouldn't crochet the scarf, wave hello.", ['wave()']), ('Do not quickly crochet the scarf, wave hello.', ['wave()']), ('Grab the crochet red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the white crochet red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crochet():
    assert _plan('Stop crocheting the scarf.') == ["stop()"]
