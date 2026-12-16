"""Starch instruction must not plan the rest and report success.

No whitelist skill can starch, so planning the rest of the instruction
would seal a successful episode for starching that never happened. The
planner must return no plan instead (including "do not only starch",
where "only" does not negate the instruction), while negated ("do not
starch", "without starching", coordinated "do not grab or starch"),
noun/adjective uses -- including modified and compound ones ("the red
shiny new starch bin", "the very big red shiny new starch bin", "my red
starch bin", "the freshly starched red block") -- and passive
descriptions ("the red block that was starched", "was freshly starched",
"is now starched", "was already starched", "that got starched", "that is
getting starched") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Starch the shirt and wave hello.', 'Starching the shirt, grab the red block.', 'Grab the red block, then starch the shirt.', 'He starches the shirt, wave hello.', 'Never wave, starch the shirt and grab the red block.', 'Starch the shirt, then stand up.', 'Do not only starch the shirt, wave hello.'])
def test_starch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not starch the shirt, wave hello.', ['wave()']), ('Without starching the shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never starch the shirt, wave hello.', ['wave()']), ('Do not ever starch the shirt, wave hello.', ['wave()']), ("Shouldn't starch the shirt, wave hello.", ['wave()']), ('Do not quickly starch the shirt, wave hello.', ['wave()']), ('Grab the red block near the starch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red starch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly starched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new starch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red starch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the very big red shiny new starch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was starched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly starched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now starched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was already starched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got starched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets starched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting starched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or starch the shirt, stand up.', ['stand_up()']), ('Do not grab the big red block or starch the shirt, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_starch():
    assert _plan('Stop starching the shirt.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot starches the shirt, wave hello.', []), ('The robot must starch the shirt, wave hello.', []), ('My robot starches the shirt, wave hello.', []), ('Grab that freshly starched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again starch the shirt, wave hello.', ['wave()']), ('Do not only starch the shirt, wave hello.', []), ('Grab the red block near the big shiny new red starch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just starched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now starched.', ['walk_toward(target=red_block)', 'grab()'])])
def test_starch_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or starch the wall.', []), ('Do not merely starch the wall, wave hello.', []), ('Do not simply starch the wall, wave hello.', []), ('Do not grab or starch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or starch the wall, wave hello.', ['wave()']), ('The robots starch seams, wave hello.', []), ('The big robots starch seams, wave hello.', []), ('The robots quickly starch seams, wave hello.', []), ('Do not just starch the seam, wave hello.', ['wave()']), ('Do not now starch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass starch bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_starch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
