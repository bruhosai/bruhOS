"""Hoe instruction must not plan the rest and report success.

No whitelist skill can hoe, so planning the rest of the instruction
would seal a successful episode for hoeing that never happened. The
planner must return no plan instead (including "do not only hoe",
where "only" does not negate the instruction), while negated ("do not
hoe", "without hoeing", coordinated "do not grab or hoe"),
noun/adjective uses -- including modified and compound ones ("the red
shiny new hoe bin", "the very big red shiny new hoe bin", "my red
hoe bin", "the freshly hoed red block") -- and passive
descriptions ("the red block that was hoed", "was freshly hoed",
"is now hoed", "was already hoed", "that got hoed", "that is
getting hoed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hoe the garden and wave hello.', 'Hoeing the garden, grab the red block.', 'Grab the red block, then hoe the garden.', 'He hoes the garden, wave hello.', 'Never wave, hoe the garden and grab the red block.', 'Hoe the garden, then stand up.', 'Do not only hoe the garden, wave hello.'])
def test_hoe_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hoe the garden, wave hello.', ['wave()']), ('Without hoeing the garden, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hoe the garden, wave hello.', ['wave()']), ('Do not ever hoe the garden, wave hello.', ['wave()']), ("Shouldn't hoe the garden, wave hello.", ['wave()']), ('Do not quickly hoe the garden, wave hello.', ['wave()']), ('Grab the red block near the hoe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red hoe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly hoed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new hoe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red hoe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the very big red shiny new hoe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was hoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly hoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now hoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was already hoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got hoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets hoed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting hoed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or hoe the garden, stand up.', ['stand_up()']), ('Do not grab the big red block or hoe the garden, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hoe():
    assert _plan('Stop hoeing the garden.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot hoes the garden, wave hello.', []), ('The robot must hoe the garden, wave hello.', []), ('My robot hoes the garden, wave hello.', []), ('Grab that freshly hoed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again hoe the garden, wave hello.', ['wave()']), ('Do not only hoe the garden, wave hello.', []), ('Grab the red block near the big shiny new red hoe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just hoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now hoed.', ['walk_toward(target=red_block)', 'grab()'])])
def test_hoe_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
