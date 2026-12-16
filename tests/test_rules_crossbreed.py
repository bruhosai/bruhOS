"""Crossbreed instruction must not plan the rest and report success.

No whitelist skill can crossbreed, so planning the rest of the instruction
would seal a successful episode for crossbreeding that never happened. The
planner must return no plan instead (including "do not only crossbreed",
where "only" does not negate the instruction), while negated ("do not
crossbreed", "without crossbreeding", coordinated "do not grab or crossbreed"),
noun/adjective uses -- including modified and compound ones ("the red
shiny new crossbreed bin", "the very big red shiny new crossbreed bin", "my red
crossbreed bin", "the freshly crossbred red block") -- and passive
descriptions ("the red block that was crossbred", "was freshly crossbred",
"is now crossbred", "was already crossbred", "that got crossbred", "that is
getting crossbred") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crossbreed the roses and wave hello.', 'Crossbreeding the roses, grab the red block.', 'Grab the red block, then crossbreed the roses.', 'He crossbreeds the roses, wave hello.', 'Never wave, crossbreed the roses and grab the red block.', 'Crossbreed the roses, then stand up.', 'Do not only crossbreed the roses, wave hello.'])
def test_crossbreed_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crossbreed the roses, wave hello.', ['wave()']), ('Without crossbreeding the roses, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crossbreed the roses, wave hello.', ['wave()']), ('Do not ever crossbreed the roses, wave hello.', ['wave()']), ("Shouldn't crossbreed the roses, wave hello.", ['wave()']), ('Do not quickly crossbreed the roses, wave hello.', ['wave()']), ('Grab the red block near the crossbreed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red crossbreed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly crossbred red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new crossbreed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red crossbreed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the very big red shiny new crossbreed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was crossbred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly crossbred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now crossbred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was already crossbred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got crossbred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets crossbred every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting crossbred.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or crossbreed the roses, stand up.', ['stand_up()']), ('Do not grab the big red block or crossbreed the roses, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crossbreed():
    assert _plan('Stop crossbreeding the roses.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot crossbreeds the plants, wave hello.', []), ('The robot must crossbreed the plants, wave hello.', []), ('My robot crossbreeds the plants, wave hello.', []), ('Grab that freshly crossbred red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again crossbreed the plants, wave hello.', ['wave()']), ('Do not only crossbreed the plants, wave hello.', []), ('Grab the red block near the big shiny new red crossbreed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just crossbred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now crossbred.', ['walk_toward(target=red_block)', 'grab()'])])
def test_crossbreed_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or crossbreed the wall.', []), ('Do not merely crossbreed the wall, wave hello.', []), ('Do not simply crossbreed the wall, wave hello.', []), ('Do not grab or crossbreed the wall, wave hello.', ['wave()']), ('Do not grab the big red block or crossbreed the wall, wave hello.', ['wave()']), ('The robots crossbreed seams, wave hello.', []), ('The big robots crossbreed seams, wave hello.', []), ('The robots quickly crossbreed seams, wave hello.', []), ('Do not just crossbreed the seam, wave hello.', ['wave()']), ('Do not now crossbreed the seam, wave hello.', ['wave()']), ('Grab the red block near the glass crossbreed bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_crossbreed_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
