"""Dice instruction must not plan the rest and report success.

No whitelist skill can dice, so planning the rest of the instruction
would seal a successful episode for dicing that never happened. The
planner must return no plan instead, while negated ("do not dice",
"without dicing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dice the onion and wave hello.', 'Dicing the onion, grab the red block.', 'Grab the red block, then dice the onion.', 'He dices the onion, wave hello.', 'Never wave, dice the onion and grab the red block.', 'Dice the onion, then stand up.'])
def test_dice_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dice the onion, wave hello.', ['wave()']), ('Without dicing the onion, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dice the onion, wave hello.', ['wave()']), ('Do not ever dice the onion, wave hello.', ['wave()']), ('Cannot dice the onion, wave hello.', ['wave()']), ("Shouldn't dice the onion, wave hello.", ['wave()']), ('Do not quickly dice the onion, wave hello.', ['wave()']), ('Grab the red block near the dice.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the pair of dice, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dice():
    assert _plan('Stop dicing the onion.') == ["stop()"]
