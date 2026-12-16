"""Uncork instruction must not plan the rest and report success.

No whitelist skill can uncork, so planning the rest of the instruction
would seal a successful episode for uncorking that never happened. The
planner must return no plan instead, while negated ("do not uncork",
"without uncorking", coordinated "do not grab or uncork"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
uncork bin", "my red uncork bin", "the freshly uncorked red block") --
and passive descriptions ("the red block that was uncorked", "was freshly
uncorked") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Uncork the bottle and wave hello.', 'Uncorking the bottle, grab the red block.', 'Grab the red block, then uncork the bottle.', 'He uncorks the bottle, wave hello.', 'Never wave, uncork the bottle and grab the red block.', 'Uncork the bottle, then stand up.'])
def test_uncork_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not uncork the bottle, wave hello.', ['wave()']), ('Without uncorking the bottle, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never uncork the bottle, wave hello.', ['wave()']), ('Do not ever uncork the bottle, wave hello.', ['wave()']), ('Cannot uncork the bottle, wave hello.', ['wave()']), ("Shouldn't uncork the bottle, wave hello.", ['wave()']), ('Do not quickly uncork the bottle, wave hello.', ['wave()']), ('Grab the red block near the uncork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red uncork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly uncorked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new uncork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red uncork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was uncorked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly uncorked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or uncork the bottle, stand up.', ['stand_up()']), ('Grab the red block that gets uncorked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or uncork the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_uncork():
    assert _plan('Stop uncorking the bottle.') == ['stop()']
