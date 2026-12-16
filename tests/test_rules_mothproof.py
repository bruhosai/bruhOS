"""Mothproof instruction must not plan the rest and report success.

No whitelist skill can mothproof, so planning the rest of the instruction
would seal a successful episode for mothproofing that never happened. The
planner must return no plan instead, while negated ("do not mothproof",
"without mothproofing", coordinated "do not grab or mothproof"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
mothproof bin", "my red mothproof bin", "the freshly mothproofed red block") --
and passive descriptions ("the red block that was mothproofed", "was freshly
mothproofed", "that got mothproofed", "that is getting mothproofed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mothproof the closet and wave hello.', 'Mothproofing the closet, grab the red block.', 'Grab the red block, then mothproof the closet.', 'He mothproofs the closet, wave hello.', 'Never wave, mothproof the closet and grab the red block.', 'Mothproof the closet, then stand up.'])
def test_mothproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mothproof the closet, wave hello.', ['wave()']), ('Without mothproofing the closet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mothproof the closet, wave hello.', ['wave()']), ('Do not ever mothproof the closet, wave hello.', ['wave()']), ('Cannot mothproof the closet, wave hello.', ['wave()']), ("Shouldn't mothproof the closet, wave hello.", ['wave()']), ('Do not quickly mothproof the closet, wave hello.', ['wave()']), ('Grab the red block near the mothproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red mothproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly mothproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new mothproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red mothproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was mothproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly mothproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got mothproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets mothproofed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting mothproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or mothproof the closet, stand up.', ['stand_up()']), ('Do not grab the big red block or mothproof the closet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mothproof():
    assert _plan('Stop mothproofing the closet.') == ['stop()']

def test_mothproof_review_controls():
    assert _plan('Do not only mothproof the wall, wave hello.') == []
    assert _plan('Do not ever again mothproof the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright mothproof bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now mothproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just mothproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got mothproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Moth-proof the wall and wave hello.') == []
    assert _plan('Moth-proofing the wall, grab the red block.') == []
    assert _plan('Grab the red block that was moth-proofed.') == ['walk_toward(target=red_block)', 'grab()']
