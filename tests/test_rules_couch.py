"""Couch instruction must not plan the rest and report success.

No whitelist skill can couch, so planning the rest of the instruction
would seal a successful episode for couching that never happened. The
planner must return no plan instead, while negated ("do not couch",
"without couching", coordinated "do not grab or couch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old couch bin", "my red couch bin", "the freshly couched red block") --
and passive descriptions ("the red block that was couched", "was just
couched", "that got couched", "that is getting couched") plan exactly as
before, and stop still wins. "Do not only couch ..." stays an
instruction; "do not ever again couch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot couches
the thread", "The robot must couch the thread"), while the demonstrative form
"Grab that freshly couched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Couch the thread and wave hello.', 'Couching the thread, grab the red block.', 'Grab the red block, then couch the thread.', 'He couches the thread, wave hello.', 'Never wave, couch the thread and grab the red block.', 'Couch the thread, then stand up.'])
def test_couch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not couch the thread, wave hello.', ['wave()']), ('Without couching the thread, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never couch the thread, wave hello.', ['wave()']), ('Do not ever couch the thread, wave hello.', ['wave()']), ('Cannot couch the thread, wave hello.', ['wave()']), ("Shouldn't couch the thread, wave hello.", ['wave()']), ('Do not quickly couch the thread, wave hello.', ['wave()']), ('Grab the red block near the couch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red couch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly couched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old couch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red couch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was couched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly couched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got couched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets couched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting couched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or couch the thread, stand up.', ['stand_up()']), ('Do not grab the big red block or couch the thread, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_couch():
    assert _plan('Stop couching the thread.') == ['stop()']


def test_couch_review_controls():
    assert _plan('Do not only couch the thread, wave hello.') == []
    assert _plan('Do not ever again couch the thread, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now couched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just couched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot couches the thread, wave hello.') == []
    assert _plan('The robot must couch the thread, wave hello.') == []
    assert _plan('Grab that freshly couched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or couch the wall.', []), ('Do not merely couch the wall, wave hello.', []), ('Do not simply couch the wall, wave hello.', []), ('Do not solely couch the wall, wave hello.', []), ('Do not grab or couch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or couch the wall, wave hello.', ['wave()']), ('The robots couch seams, wave hello.', []), ('The big robots couch seams, wave hello.', []), ('The robots quickly couch seams, wave hello.', []), ('Do not just couch the seam, wave hello.', ['wave()']), ('Do not now couch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass couch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children couch hides, wave hello.', []), ('The robots do couch hides, wave hello.', []), ('Do not grab the block, wave or couch the wall, stand up.', [])])
def test_couch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
