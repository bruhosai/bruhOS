"""Dowel instruction must not plan the rest and report success.

No whitelist skill can dowel, so planning the rest of the instruction
would seal a successful episode for doweling that never happened. The
planner must return no plan instead, while negated ("do not dowel",
"without doweling", coordinated "do not grab or dowel"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old dowel bin", "my red dowel bin", "the freshly doweled red block") --
and passive descriptions ("the red block that was doweled", "was just
doweled", "that got doweled", "that is getting doweled") plan exactly as
before, and stop still wins. "Do not only dowel ..." stays an
instruction; "do not ever again dowel ..." does not. The noun
exemption never covers a subject verb phrase ("The robot dowels
the joint", "The robot must dowel the joint"), while the demonstrative form
"Grab that freshly doweled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dowel the joint and wave hello.', 'Doweling the joint, grab the red block.', 'Grab the red block, then dowel the joint.', 'He dowels the joint, wave hello.', 'Never wave, dowel the joint and grab the red block.', 'Dowel the joint, then stand up.'])
def test_dowel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dowel the joint, wave hello.', ['wave()']), ('Without doweling the joint, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dowel the joint, wave hello.', ['wave()']), ('Do not ever dowel the joint, wave hello.', ['wave()']), ('Cannot dowel the joint, wave hello.', ['wave()']), ("Shouldn't dowel the joint, wave hello.", ['wave()']), ('Do not quickly dowel the joint, wave hello.', ['wave()']), ('Grab the red block near the dowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red dowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly doweled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old dowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red dowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was doweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly doweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got doweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets doweled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting doweled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or dowel the joint, stand up.', ['stand_up()']), ('Do not grab the big red block or dowel the joint, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dowel():
    assert _plan('Stop doweling the joint.') == ['stop()']


def test_dowel_review_controls():
    assert _plan('Do not only dowel the joint, wave hello.') == []
    assert _plan('Do not ever again dowel the joint, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now doweled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just doweled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot dowels the joint, wave hello.') == []
    assert _plan('The robot must dowel the joint, wave hello.') == []
    assert _plan('Grab that freshly doweled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or dowel the wall.', []), ('Do not merely dowel the wall, wave hello.', []), ('Do not simply dowel the wall, wave hello.', []), ('Do not solely dowel the wall, wave hello.', []), ('Do not grab or dowel the wall, wave hello.', ['wave()']), ('Do not grab the big red block or dowel the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor dowel the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from doweling the wall, wave hello.', ['wave()']), ('Avoid doweling the wall, wave hello.', ['wave()']), ('Skip doweling the wall, wave hello.', ['wave()']), ('The robots in the lab dowel seams, wave hello.', []), ('The robots that work dowel seams, wave hello.', []), ('The police dowel trays, wave hello.', []), ('The alumni dowel trays, wave hello.', []), ('Do not grab the big red block near the blue box or dowel the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly doweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently doweled.', ['walk_toward(target=red_block)', 'grab()']), ('Doweling is slow, wave hello.', ['wave()']), ('Dowel bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the dowels.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining doweled, wave hello.', []), ('Do a dowel wave.', []), ('Do not grab and dowel the wall, wave hello.', ['wave()']), ('Do not under any circumstances dowel the wall, wave hello.', ['wave()']), ('Do wel the wall and wave hello.', []), ('Do not do wel the wall, wave hello.', ['wave()']), ('The robots dowel seams, wave hello.', []), ('The big robots dowel seams, wave hello.', []), ('The robots quickly dowel seams, wave hello.', []), ('Do not just dowel the seam, wave hello.', ['wave()']), ('Do not now dowel the seam, wave hello.', ['wave()']), ('Grab the red block near the glass dowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children dowel hides, wave hello.', []), ('The robots do dowel hides, wave hello.', []), ('Do not grab the block, wave or dowel the wall, stand up.', []), ('The robots often dowel seams, wave hello.', []), ('The robots together dowel seams, wave hello.', [])])
def test_dowel_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
