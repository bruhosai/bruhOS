"""Krausen instruction must not plan the rest and report success.

No whitelist skill can krausen, so planning the rest of the instruction
would seal a successful episode for krausening that never happened. The
planner must return no plan instead, while negated ("do not krausen",
"without krausening", coordinated "do not grab or krausen"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old krausen bin", "my red krausen bin", "the freshly krausened red block") --
and passive descriptions ("the red block that was krausened", "was just
krausened", "that got krausened", "that is getting krausened") plan exactly as
before, and stop still wins. "Do not only krausen ..." stays an
instruction; "do not ever again krausen ..." does not. The noun
exemption never covers a subject verb phrase ("The robot krausens
the beer", "The robot must krausen the beer"), while the demonstrative form
"Grab that freshly krausened red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Krausen the beer and wave hello.', 'Krausening the beer, grab the red block.', 'Grab the red block, then krausen the beer.', 'He krausens the beer, wave hello.', 'Never wave, krausen the beer and grab the red block.', 'Krausen the beer, then stand up.'])
def test_krausen_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not krausen the beer, wave hello.', ['wave()']), ('Without krausening the beer, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never krausen the beer, wave hello.', ['wave()']), ('Do not ever krausen the beer, wave hello.', ['wave()']), ('Cannot krausen the beer, wave hello.', ['wave()']), ("Shouldn't krausen the beer, wave hello.", ['wave()']), ('Do not quickly krausen the beer, wave hello.', ['wave()']), ('Grab the red block near the krausen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red krausen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly krausened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old krausen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red krausen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was krausened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly krausened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got krausened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets krausened every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting krausened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or krausen the beer, stand up.', ['stand_up()']), ('Do not grab the big red block or krausen the beer, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_krausen():
    assert _plan('Stop krausening the beer.') == ['stop()']


def test_krausen_review_controls():
    assert _plan('Do not only krausen the beer, wave hello.') == []
    assert _plan('Do not ever again krausen the beer, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now krausened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just krausened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot krausens the beer, wave hello.') == []
    assert _plan('The robot must krausen the beer, wave hello.') == []
    assert _plan('Grab that freshly krausened red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or krausen the wall.', []), ('Do not merely krausen the wall, wave hello.', []), ('Do not simply krausen the wall, wave hello.', []), ('Do not solely krausen the wall, wave hello.', []), ('Do not grab or krausen the wall, wave hello.', ['wave()']), ('Do not grab the big red block or krausen the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor krausen the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from krausening the wall, wave hello.', ['wave()']), ('Avoid krausening the wall, wave hello.', ['wave()']), ('Skip krausening the wall, wave hello.', ['wave()']), ('The robots krausen seams, wave hello.', []), ('The big robots krausen seams, wave hello.', []), ('The robots quickly krausen seams, wave hello.', []), ('Do not just krausen the seam, wave hello.', ['wave()']), ('Do not now krausen the seam, wave hello.', ['wave()']), ('Grab the red block near the glass krausen bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children krausen hides, wave hello.', []), ('The robots do krausen hides, wave hello.', []), ('Do not grab the block, wave or krausen the wall, stand up.', [])])
def test_krausen_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or krausen the wall.', []), ('Do not merely krausen the wall, wave hello.', []), ('Do not simply krausen the wall, wave hello.', []), ('Do not solely krausen the wall, wave hello.', []), ('Do not grab or krausen the wall, wave hello.', ['wave()']), ('Do not grab the big red block or krausen the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor krausen the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from krausening the wall, wave hello.', ['wave()']), ('Avoid krausening the wall, wave hello.', ['wave()']), ('Skip krausening the wall, wave hello.', ['wave()']), ('The robots in the lab krausen seams, wave hello.', []), ('The robots that work krausen seams, wave hello.', []), ('The police krausen trays, wave hello.', []), ('The alumni krausen trays, wave hello.', []), ('Do not grab the big red block near the blue box or krausen the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly krausened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently krausened.', ['walk_toward(target=red_block)', 'grab()']), ('Krausening is slow, wave hello.', ['wave()']), ('Krausen bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots krausen seams, wave hello.', []), ('The big robots krausen seams, wave hello.', []), ('The robots quickly krausen seams, wave hello.', []), ('Do not just krausen the seam, wave hello.', ['wave()']), ('Do not now krausen the seam, wave hello.', ['wave()']), ('Grab the red block near the glass krausen bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children krausen hides, wave hello.', []), ('The robots do krausen hides, wave hello.', []), ('Do not grab the block, wave or krausen the wall, stand up.', []), ('The robots often krausen seams, wave hello.', []), ('The robots together krausen seams, wave hello.', [])])
def test_krausen_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
