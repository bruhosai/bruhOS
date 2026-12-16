"""Bulletproof instruction must not plan the rest and report success.

No whitelist skill can bulletproof, so planning the rest of the instruction
would seal a successful episode for bulletproofing that never happened. The
planner must return no plan instead (including "do not only bulletproof",
where "only" does not negate the instruction), while negated ("do not
bulletproof", "without bulletproofing", coordinated "do not grab or bulletproof"),
noun/adjective uses -- including modified and compound ones ("the red
shiny new bulletproof bin", "the very big red shiny new bulletproof bin", "my red
bulletproof bin", "the freshly bulletproofed red block") -- and passive
descriptions ("the red block that was bulletproofed", "was freshly bulletproofed",
"is now bulletproofed", "was already bulletproofed", "that got bulletproofed", "that is
getting bulletproofed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bulletproof the vest and wave hello.', 'Bulletproofing the vest, grab the red block.', 'Grab the red block, then bulletproof the vest.', 'He bulletproofs the vest, wave hello.', 'Never wave, bulletproof the vest and grab the red block.', 'Bulletproof the vest, then stand up.', 'Do not only bulletproof the vest, wave hello.'])
def test_bulletproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bulletproof the vest, wave hello.', ['wave()']), ('Without bulletproofing the vest, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bulletproof the vest, wave hello.', ['wave()']), ('Do not ever bulletproof the vest, wave hello.', ['wave()']), ("Shouldn't bulletproof the vest, wave hello.", ['wave()']), ('Do not quickly bulletproof the vest, wave hello.', ['wave()']), ('Grab the red block near the bulletproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bulletproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bulletproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bulletproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bulletproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the very big red shiny new bulletproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bulletproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bulletproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now bulletproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was already bulletproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bulletproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bulletproofed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bulletproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bulletproof the vest, stand up.', ['stand_up()']), ('Do not grab the big red block or bulletproof the vest, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bulletproof():
    assert _plan('Stop bulletproofing the vest.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot bulletproofs the vest, wave hello.', []), ('The robot must bulletproof the vest, wave hello.', []), ('My robot bulletproofs the vest, wave hello.', []), ('Grab that freshly bulletproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again bulletproof the vest, wave hello.', ['wave()']), ('Do not only bulletproof the vest, wave hello.', []), ('Grab the red block near the big shiny new red bulletproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just bulletproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now bulletproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Bullet-proof the vest, wave hello.', [])])
def test_bulletproof_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
