"""Scorify instruction must not plan the rest and report success.

No whitelist skill can scorify, so planning the rest of the instruction
would seal a successful episode for scorifying that never happened. The
planner must return no plan instead, while negated ("do not scorify",
"without scorifying", coordinated "do not grab or scorify"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old scorify bin", "my red scorify bin", "the freshly scorified red block") --
and passive descriptions ("the red block that was scorified", "was just
scorified", "that got scorified", "that is getting scorified") plan exactly as
before, and stop still wins. "Do not only scorify ..." stays an
instruction; "do not ever again scorify ..." does not. The noun
exemption never covers a subject verb phrase ("The robot scorifies
the ore", "The robot must scorify the ore"), while the demonstrative form
"Grab that freshly scorified red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scorify the ore and wave hello.', 'Scorifying the ore, grab the red block.', 'Grab the red block, then scorify the ore.', 'He scorifies the ore, wave hello.', 'Never wave, scorify the ore and grab the red block.', 'Scorify the ore, then stand up.'])
def test_scorify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scorify the ore, wave hello.', ['wave()']), ('Without scorifying the ore, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scorify the ore, wave hello.', ['wave()']), ('Do not ever scorify the ore, wave hello.', ['wave()']), ('Cannot scorify the ore, wave hello.', ['wave()']), ("Shouldn't scorify the ore, wave hello.", ['wave()']), ('Do not quickly scorify the ore, wave hello.', ['wave()']), ('Grab the red block near the scorify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red scorify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly scorified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old scorify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red scorify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was scorified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly scorified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got scorified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets scorified every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting scorified.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or scorify the ore, stand up.', ['stand_up()']), ('Do not grab the big red block or scorify the ore, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scorify():
    assert _plan('Stop scorifying the ore.') == ['stop()']


def test_scorify_review_controls():
    assert _plan('Do not only scorify the ore, wave hello.') == []
    assert _plan('Do not ever again scorify the ore, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now scorified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just scorified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot scorifies the ore, wave hello.') == []
    assert _plan('The robot must scorify the ore, wave hello.') == []
    assert _plan('Grab that freshly scorified red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or scorify the wall.', []), ('Do not merely scorify the wall, wave hello.', []), ('Do not simply scorify the wall, wave hello.', []), ('Do not solely scorify the wall, wave hello.', []), ('Do not grab or scorify the wall, wave hello.', ['wave()']), ('Do not grab the big red block or scorify the wall, wave hello.', ['wave()']), ('The robots scorify seams, wave hello.', []), ('The big robots scorify seams, wave hello.', []), ('The robots quickly scorify seams, wave hello.', []), ('Do not just scorify the seam, wave hello.', ['wave()']), ('Do not now scorify the seam, wave hello.', ['wave()']), ('Grab the red block near the glass scorify bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children scorify hides, wave hello.', []), ('The robots do scorify hides, wave hello.', []), ('Do not grab the block, wave or scorify the wall, stand up.', [])])
def test_scorify_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
