"""Plow instruction must not plan the rest and report success.

No whitelist skill can plow, so planning the rest of the instruction
would seal a successful episode for plowing that never happened. The
planner must return no plan instead (including "do not only plow",
where "only" does not negate the instruction), while negated ("do not
plow", "without plowing", coordinated "do not grab or plow"),
noun/adjective uses -- including modified and compound ones ("the red
shiny new plow bin", "the very big red shiny new plow bin", "my red
plow bin", "the freshly plowed red block") -- and passive
descriptions ("the red block that was plowed", "was freshly plowed",
"is now plowed", "was already plowed", "that got plowed", "that is
getting plowed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Plow the field and wave hello.', 'Plowing the field, grab the red block.', 'Grab the red block, then plow the field.', 'He plows the field, wave hello.', 'Never wave, plow the field and grab the red block.', 'Plow the field, then stand up.', 'Do not only plow the field, wave hello.'])
def test_plow_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not plow the field, wave hello.', ['wave()']), ('Without plowing the field, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never plow the field, wave hello.', ['wave()']), ('Do not ever plow the field, wave hello.', ['wave()']), ("Shouldn't plow the field, wave hello.", ['wave()']), ('Do not quickly plow the field, wave hello.', ['wave()']), ('Grab the red block near the plow bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red plow bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly plowed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new plow bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red plow bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the very big red shiny new plow bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was plowed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly plowed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now plowed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was already plowed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got plowed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets plowed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting plowed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or plow the field, stand up.', ['stand_up()']), ('Do not grab the big red block or plow the field, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_plow():
    assert _plan('Stop plowing the field.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot plows the field, wave hello.', []), ('The robot must plow the field, wave hello.', []), ('My robot plows the field, wave hello.', []), ('Grab that freshly plowed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again plow the field, wave hello.', ['wave()']), ('Do not only plow the field, wave hello.', []), ('Grab the red block near the big shiny new red plow bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just plowed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now plowed.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plow_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
