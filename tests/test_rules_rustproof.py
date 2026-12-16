"""Rustproof instruction must not plan the rest and report success.

No whitelist skill can rustproof, so planning the rest of the instruction
would seal a successful episode for rustproofing that never happened. The
planner must return no plan instead, while negated ("do not rustproof",
"without rustproofing", coordinated "do not grab or rustproof"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
rustproof bin", "my red rustproof bin", "the freshly rustproofed red block") --
and passive descriptions ("the red block that was rustproofed", "was freshly
rustproofed", "that got rustproofed", "that is getting rustproofed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rustproof the gate and wave hello.', 'Rustproofing the gate, grab the red block.', 'Grab the red block, then rustproof the gate.', 'He rustproofs the gate, wave hello.', 'Never wave, rustproof the gate and grab the red block.', 'Rustproof the gate, then stand up.'])
def test_rustproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rustproof the gate, wave hello.', ['wave()']), ('Without rustproofing the gate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rustproof the gate, wave hello.', ['wave()']), ('Do not ever rustproof the gate, wave hello.', ['wave()']), ('Cannot rustproof the gate, wave hello.', ['wave()']), ("Shouldn't rustproof the gate, wave hello.", ['wave()']), ('Do not quickly rustproof the gate, wave hello.', ['wave()']), ('Grab the red block near the rustproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rustproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly rustproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new rustproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red rustproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was rustproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly rustproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got rustproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets rustproofed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting rustproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or rustproof the gate, stand up.', ['stand_up()']), ('Do not grab the big red block or rustproof the gate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rustproof():
    assert _plan('Stop rustproofing the gate.') == ['stop()']

def test_rustproof_review_controls():
    assert _plan('Do not only rustproof the wall, wave hello.') == []
    assert _plan('Do not ever again rustproof the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright rustproof bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now rustproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just rustproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got rustproofed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Rust-proof the wall and wave hello.') == []
    assert _plan('Rust-proofing the wall, grab the red block.') == []
    assert _plan('Grab the red block that was rust-proofed.') == ['walk_toward(target=red_block)', 'grab()']
