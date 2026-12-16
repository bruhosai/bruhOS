"""Shatterproof instruction must not plan the rest and report success.

No whitelist skill can shatterproof, so planning the rest of the instruction
would seal a successful episode for shatterproofing that never happened. The
planner must return no plan instead (including "do not only shatterproof",
where "only" does not negate the instruction), while negated ("do not
shatterproof", "without shatterproofing", coordinated "do not grab or shatterproof"),
noun/adjective uses -- including modified and compound ones ("the red
shiny new shatterproof bin", "the very big red shiny new shatterproof bin", "my red
shatterproof bin", "the freshly shatterproofed red block") -- and passive
descriptions ("the red block that was shatterproofed", "was freshly shatterproofed",
"is now shatterproofed", "was already shatterproofed", "that got shatterproofed", "that is
getting shatterproofed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shatterproof the window and wave hello.', 'Shatterproofing the window, grab the red block.', 'Grab the red block, then shatterproof the window.', 'He shatterproofs the window, wave hello.', 'Never wave, shatterproof the window and grab the red block.', 'Shatterproof the window, then stand up.', 'Do not only shatterproof the window, wave hello.'])
def test_shatterproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shatterproof the window, wave hello.', ['wave()']), ('Without shatterproofing the window, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shatterproof the window, wave hello.', ['wave()']), ('Do not ever shatterproof the window, wave hello.', ['wave()']), ("Shouldn't shatterproof the window, wave hello.", ['wave()']), ('Do not quickly shatterproof the window, wave hello.', ['wave()']), ('Grab the red block near the shatterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shatterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly shatterproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new shatterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red shatterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the very big red shiny new shatterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was shatterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly shatterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now shatterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was already shatterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got shatterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets shatterproofed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting shatterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or shatterproof the window, stand up.', ['stand_up()']), ('Do not grab the big red block or shatterproof the window, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shatterproof():
    assert _plan('Stop shatterproofing the window.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot shatterproofs the window, wave hello.', []), ('The robot must shatterproof the window, wave hello.', []), ('My robot shatterproofs the window, wave hello.', []), ('Grab that freshly shatterproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again shatterproof the window, wave hello.', ['wave()']), ('Do not only shatterproof the window, wave hello.', []), ('Grab the red block near the big shiny new red shatterproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just shatterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now shatterproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Shatter-proof the window, wave hello.', [])])
def test_shatterproof_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
