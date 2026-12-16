"""Childproof instruction must not plan the rest and report success.

No whitelist skill can childproof, so planning the rest of the instruction
would seal a successful episode for childproofing that never happened. The
planner must return no plan instead (including "do not only childproof",
where "only" does not negate the instruction), while negated ("do not
childproof", "without childproofing", coordinated "do not grab or childproof"),
noun/adjective uses -- including modified and compound ones ("the red
shiny new childproof bin", "the very big red shiny new childproof bin", "my red
childproof bin", "the freshly childproofed red block") -- and passive
descriptions ("the red block that was childproofed", "was freshly childproofed",
"is now childproofed", "was already childproofed", "that got childproofed", "that is
getting childproofed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Childproof the cabinet and wave hello.', 'Childproofing the cabinet, grab the red block.', 'Grab the red block, then childproof the cabinet.', 'He childproofs the cabinet, wave hello.', 'Never wave, childproof the cabinet and grab the red block.', 'Childproof the cabinet, then stand up.', 'Do not only childproof the cabinet, wave hello.'])
def test_childproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not childproof the cabinet, wave hello.', ['wave()']), ('Without childproofing the cabinet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never childproof the cabinet, wave hello.', ['wave()']), ('Do not ever childproof the cabinet, wave hello.', ['wave()']), ("Shouldn't childproof the cabinet, wave hello.", ['wave()']), ('Do not quickly childproof the cabinet, wave hello.', ['wave()']), ('Grab the red block near the childproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red childproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly childproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new childproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red childproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the very big red shiny new childproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was childproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly childproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now childproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was already childproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got childproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets childproofed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting childproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or childproof the cabinet, stand up.', ['stand_up()']), ('Do not grab the big red block or childproof the cabinet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_childproof():
    assert _plan('Stop childproofing the cabinet.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot childproofs the cabinet, wave hello.', []), ('The robot must childproof the cabinet, wave hello.', []), ('My robot childproofs the cabinet, wave hello.', []), ('Grab that freshly childproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again childproof the cabinet, wave hello.', ['wave()']), ('Do not only childproof the cabinet, wave hello.', []), ('Grab the red block near the big shiny new red childproof bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just childproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now childproofed.', ['walk_toward(target=red_block)', 'grab()']), ('Child-proof the cabinet, wave hello.', [])])
def test_childproof_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
