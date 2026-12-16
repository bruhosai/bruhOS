"""Fireproof instruction must not plan the rest and report success.

No whitelist skill can fireproof, so planning the rest of the instruction
would seal a successful episode for fireproofing that never happened. The
planner must return no plan instead, while negated ("do not fireproof",
"without fireproofing", coordinated "do not grab or fireproof"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
fireproof bin", "my red fireproof bin", "the freshly fireproofed red block") --
and passive descriptions ("the red block that was fireproofed", "was freshly
fireproofed", "that got fireproofed", "that is getting fireproofed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fireproof the door and wave hello.', 'Fireproofing the door, grab the red block.', 'Grab the red block, then fireproof the door.', 'He fireproofs the door, wave hello.', 'Never wave, fireproof the door and grab the red block.', 'Fireproof the door, then stand up.'])
def test_fireproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fireproof the door, wave hello.', ['wave()']), ('Without fireproofing the door, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fireproof the door, wave hello.', ['wave()']), ('Do not ever fireproof the door, wave hello.', ['wave()']), ('Cannot fireproof the door, wave hello.', ['wave()']), ("Shouldn't fireproof the door, wave hello.", ['wave()']), ('Do not quickly fireproof the door, wave hello.', ['wave()']), ('Grab the red block near the fireproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red fireproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly fireproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new fireproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red fireproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was fireproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly fireproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got fireproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets fireproofed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting fireproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or fireproof the door, stand up.', ['stand_up()']), ('Do not grab the big red block or fireproof the door, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fireproof():
    assert _plan('Stop fireproofing the door.') == ['stop()']

def test_fireproof_review_controls():
    assert _plan('Do not only fireproof the wall, wave hello.') == []
    assert _plan('Do not ever again fireproof the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright fireproof bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now fireproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just fireproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got fireproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Fire-proof the wall and wave hello.') == []
    assert _plan('Fire-proofing the wall, grab the red block.') == []
    assert _plan('Grab the red block that was fire-proofed.') == ['walk_toward(target=red_block)', 'grab()']
