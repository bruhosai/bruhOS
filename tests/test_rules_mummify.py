"""Mummify instruction must not plan the rest and report success.

No whitelist skill can mummify, so planning the rest of the instruction
would seal a successful episode for mummifying that never happened. The
planner must return no plan instead, while negated ("do not mummify",
"without mummifying", coordinated "do not grab or mummify"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
mummify bin", "my red mummify bin", "the freshly mummified red block") --
and passive descriptions ("the red block that was mummified", "was freshly
mummified", "that got mummified", "that is getting mummified") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mummify the body and wave hello.', 'Mummifying the body, grab the red block.', 'Grab the red block, then mummify the body.', 'He mummifies the body, wave hello.', 'Never wave, mummify the body and grab the red block.', 'Mummify the body, then stand up.'])
def test_mummify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mummify the body, wave hello.', ['wave()']), ('Without mummifying the body, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mummify the body, wave hello.', ['wave()']), ('Do not ever mummify the body, wave hello.', ['wave()']), ('Cannot mummify the body, wave hello.', ['wave()']), ("Shouldn't mummify the body, wave hello.", ['wave()']), ('Do not quickly mummify the body, wave hello.', ['wave()']), ('Grab the red block near the mummify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red mummify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly mummified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new mummify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red mummify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was mummified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly mummified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got mummified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets mummified every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting mummified.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or mummify the body, stand up.', ['stand_up()']), ('Do not grab the big red block or mummify the body, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mummify():
    assert _plan('Stop mummifying the body.') == ['stop()']

def test_mummify_review_controls():
    assert _plan('Do not only mummify the wall, wave hello.') == []
    assert _plan('Do not ever again mummify the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright mummify bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now mummified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just mummified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got mummified.') == ['walk_toward(target=red_block)', 'grab()']
