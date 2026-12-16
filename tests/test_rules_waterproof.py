"""Waterproof instruction must not plan the rest and report success.

No whitelist skill can waterproof, so planning the rest of the instruction
would seal a successful episode for waterproofing that never happened. The
planner must return no plan instead, while negated ("do not waterproof",
"without waterproofing", coordinated "do not grab or waterproof"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
waterproof bin", "my red waterproof bin", "the freshly waterproofed red block") --
and passive descriptions ("the red block that was waterproofed", "was freshly
waterproofed", "that got waterproofed", "that is getting waterproofed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Waterproof the jacket and wave hello.', 'Waterproofing the jacket, grab the red block.', 'Grab the red block, then waterproof the jacket.', 'He waterproofs the jacket, wave hello.', 'Never wave, waterproof the jacket and grab the red block.', 'Waterproof the jacket, then stand up.'])
def test_waterproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not waterproof the jacket, wave hello.', ['wave()']), ('Without waterproofing the jacket, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never waterproof the jacket, wave hello.', ['wave()']), ('Do not ever waterproof the jacket, wave hello.', ['wave()']), ('Cannot waterproof the jacket, wave hello.', ['wave()']), ("Shouldn't waterproof the jacket, wave hello.", ['wave()']), ('Do not quickly waterproof the jacket, wave hello.', ['wave()']), ('Grab the red block near the waterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red waterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly waterproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new waterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red waterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was waterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly waterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got waterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets waterproofed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting waterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or waterproof the jacket, stand up.', ['stand_up()']), ('Do not grab the big red block or waterproof the jacket, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_waterproof():
    assert _plan('Stop waterproofing the jacket.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot waterproofs the jacket, wave hello.', []), ('The robot must waterproof the jacket, wave hello.', []), ('My robot waterproofs the jacket, wave hello.', []), ('Grab that freshly waterproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again waterproof the jacket, wave hello.', ['wave()']), ('Do not only waterproof the jacket, wave hello.', []), ('Grab the red block near the big shiny new red waterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just waterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now waterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Water-proof the jacket, wave hello.', [])])
def test_waterproof_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
