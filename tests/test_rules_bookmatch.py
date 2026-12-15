"""Bookmatch instruction must not plan the rest and report success.

No whitelist skill can bookmatch, so planning the rest of the instruction
would seal a successful episode for bookmatching that never happened. The
planner must return no plan instead, while negated ("do not bookmatch",
"without bookmatching", coordinated "do not grab or bookmatch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bookmatch bin", "my red bookmatch bin", "the freshly bookmatched red block") --
and passive descriptions ("the red block that was bookmatched", "was just
bookmatched", "that got bookmatched", "that is getting bookmatched") plan exactly as
before, and stop still wins. "Do not only bookmatch ..." stays an
instruction; "do not ever again bookmatch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bookmatches
the veneer", "The robot must bookmatch the veneer"), while the demonstrative form
"Grab that freshly bookmatched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bookmatch the veneer and wave hello.', 'Bookmatching the veneer, grab the red block.', 'Grab the red block, then bookmatch the veneer.', 'He bookmatches the veneer, wave hello.', 'Never wave, bookmatch the veneer and grab the red block.', 'Bookmatch the veneer, then stand up.'])
def test_bookmatch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bookmatch the veneer, wave hello.', ['wave()']), ('Without bookmatching the veneer, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bookmatch the veneer, wave hello.', ['wave()']), ('Do not ever bookmatch the veneer, wave hello.', ['wave()']), ('Cannot bookmatch the veneer, wave hello.', ['wave()']), ("Shouldn't bookmatch the veneer, wave hello.", ['wave()']), ('Do not quickly bookmatch the veneer, wave hello.', ['wave()']), ('Grab the red block near the bookmatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bookmatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bookmatched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bookmatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bookmatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bookmatched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bookmatched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bookmatched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bookmatched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bookmatched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bookmatch the veneer, stand up.', ['stand_up()']), ('Do not grab the big red block or bookmatch the veneer, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bookmatch():
    assert _plan('Stop bookmatching the veneer.') == ['stop()']


def test_bookmatch_review_controls():
    assert _plan('Do not only bookmatch the veneer, wave hello.') == []
    assert _plan('Do not ever again bookmatch the veneer, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bookmatched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bookmatched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bookmatches the veneer, wave hello.') == []
    assert _plan('The robot must bookmatch the veneer, wave hello.') == []
    assert _plan('Grab that freshly bookmatched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bookmatch the wall.', []), ('Do not merely bookmatch the wall, wave hello.', []), ('Do not simply bookmatch the wall, wave hello.', []), ('Do not solely bookmatch the wall, wave hello.', []), ('Grab the red block, neither wave nor bookmatch the wall.', ['wave()']), ('Refrain from bookmatching the wall, wave hello.', ['wave()']), ('Avoid bookmatching the wall, wave hello.', ['wave()']), ('Skip bookmatching the wall, wave hello.', ['wave()']), ('The robots in the lab bookmatch seams, wave hello.', []), ('The robots that work bookmatch seams, wave hello.', []), ('The police bookmatch trays, wave hello.', []), ('The alumni bookmatch trays, wave hello.', []), ('Do not grab the big red block near the blue box or bookmatch the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bookmatched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bookmatched.', ['walk_toward(target=red_block)', 'grab()']), ('Bookmatching is slow, wave hello.', ['wave()']), ('Bookmatch bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots bookmatch seams, wave hello.', []), ('The big robots bookmatch seams, wave hello.', []), ('The robots quickly bookmatch seams, wave hello.', []), ('Do not just bookmatch the seam, wave hello.', ['wave()']), ('Do not now bookmatch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bookmatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bookmatch hides, wave hello.', []), ('The robots do bookmatch hides, wave hello.', []), ('Do not grab the block, wave or bookmatch the wall, stand up.', []), ('The robots often bookmatch seams, wave hello.', []), ('The robots together bookmatch seams, wave hello.', [])])
def test_bookmatch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bookmatch the wall.', []), ('Do not merely bookmatch the wall, wave hello.', []), ('Do not simply bookmatch the wall, wave hello.', []), ('Do not solely bookmatch the wall, wave hello.', []), ('Do not grab or bookmatch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bookmatch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor bookmatch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from bookmatching the wall, wave hello.', ['wave()']), ('Avoid bookmatching the wall, wave hello.', ['wave()']), ('Skip bookmatching the wall, wave hello.', ['wave()']), ('The robots in the lab bookmatch seams, wave hello.', []), ('The robots that work bookmatch seams, wave hello.', []), ('The police bookmatch trays, wave hello.', []), ('The alumni bookmatch trays, wave hello.', []), ('Do not grab the big red block near the blue box or bookmatch the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bookmatched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bookmatched.', ['walk_toward(target=red_block)', 'grab()']), ('Bookmatching is slow, wave hello.', ['wave()']), ('Bookmatch bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the bookmatches.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining bookmatched, wave hello.', []), ('Do a bookmatch wave.', []), ('Do not grab and bookmatch the wall, wave hello.', ['wave()']), ('Do not under any circumstances bookmatch the wall, wave hello.', ['wave()']), ('Bo okmatch the wall and wave hello.', []), ('Do not bo okmatch the wall, wave hello.', ['wave()']), ('Grab the red block and use the bookmatch on it.', []), ('Grab the red block and apply the bookmatch to it.', []), ('Wave hello and pour the bookmatch on the block.', []), ('Grab the red block near the bookmatch on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots bookmatch seams, wave hello.', []), ('The big robots bookmatch seams, wave hello.', []), ('The robots quickly bookmatch seams, wave hello.', []), ('Do not just bookmatch the seam, wave hello.', ['wave()']), ('Do not now bookmatch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bookmatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bookmatch hides, wave hello.', []), ('The robots do bookmatch hides, wave hello.', []), ('Do not grab the block, wave or bookmatch the wall, stand up.', []), ('The robots often bookmatch seams, wave hello.', []), ('The robots together bookmatch seams, wave hello.', [])])
def test_bookmatch_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
