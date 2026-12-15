"""Lauter instruction must not plan the rest and report success.

No whitelist skill can lauter, so planning the rest of the instruction
would seal a successful episode for lautering that never happened. The
planner must return no plan instead, while negated ("do not lauter",
"without lautering", coordinated "do not grab or lauter"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old lauter bin", "my red lauter bin", "the freshly lautered red block") --
and passive descriptions ("the red block that was lautered", "was just
lautered", "that got lautered", "that is getting lautered") plan exactly as
before, and stop still wins. "Do not only lauter ..." stays an
instruction; "do not ever again lauter ..." does not. The noun
exemption never covers a subject verb phrase ("The robot lauters
the mash", "The robot must lauter the mash"), while the demonstrative form
"Grab that freshly lautered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Lauter the mash and wave hello.', 'Lautering the mash, grab the red block.', 'Grab the red block, then lauter the mash.', 'He lauters the mash, wave hello.', 'Never wave, lauter the mash and grab the red block.', 'Lauter the mash, then stand up.'])
def test_lauter_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not lauter the mash, wave hello.', ['wave()']), ('Without lautering the mash, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never lauter the mash, wave hello.', ['wave()']), ('Do not ever lauter the mash, wave hello.', ['wave()']), ('Cannot lauter the mash, wave hello.', ['wave()']), ("Shouldn't lauter the mash, wave hello.", ['wave()']), ('Do not quickly lauter the mash, wave hello.', ['wave()']), ('Grab the red block near the lauter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red lauter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly lautered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old lauter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red lauter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was lautered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly lautered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got lautered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets lautered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting lautered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or lauter the mash, stand up.', ['stand_up()']), ('Do not grab the big red block or lauter the mash, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lauter():
    assert _plan('Stop lautering the mash.') == ['stop()']


def test_lauter_review_controls():
    assert _plan('Do not only lauter the mash, wave hello.') == []
    assert _plan('Do not ever again lauter the mash, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now lautered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just lautered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot lauters the mash, wave hello.') == []
    assert _plan('The robot must lauter the mash, wave hello.') == []
    assert _plan('Grab that freshly lautered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or lauter the wall.', []), ('Do not merely lauter the wall, wave hello.', []), ('Do not simply lauter the wall, wave hello.', []), ('Do not solely lauter the wall, wave hello.', []), ('Do not grab or lauter the wall, wave hello.', ['wave()']), ('Do not grab the big red block or lauter the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor lauter the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from lautering the wall, wave hello.', ['wave()']), ('Avoid lautering the wall, wave hello.', ['wave()']), ('Skip lautering the wall, wave hello.', ['wave()']), ('The robots lauter seams, wave hello.', []), ('The big robots lauter seams, wave hello.', []), ('The robots quickly lauter seams, wave hello.', []), ('Do not just lauter the seam, wave hello.', ['wave()']), ('Do not now lauter the seam, wave hello.', ['wave()']), ('Grab the red block near the glass lauter bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children lauter hides, wave hello.', []), ('The robots do lauter hides, wave hello.', []), ('Do not grab the block, wave or lauter the wall, stand up.', [])])
def test_lauter_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or lauter the wall.', []), ('Do not merely lauter the wall, wave hello.', []), ('Do not simply lauter the wall, wave hello.', []), ('Do not solely lauter the wall, wave hello.', []), ('Do not grab or lauter the wall, wave hello.', ['wave()']), ('Do not grab the big red block or lauter the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor lauter the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from lautering the wall, wave hello.', ['wave()']), ('Avoid lautering the wall, wave hello.', ['wave()']), ('Skip lautering the wall, wave hello.', ['wave()']), ('The robots in the lab lauter seams, wave hello.', []), ('The robots that work lauter seams, wave hello.', []), ('The police lauter trays, wave hello.', []), ('The alumni lauter trays, wave hello.', []), ('Do not grab the big red block near the blue box or lauter the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly lautered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently lautered.', ['walk_toward(target=red_block)', 'grab()']), ('Lautering is slow, wave hello.', ['wave()']), ('Lauter bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots lauter seams, wave hello.', []), ('The big robots lauter seams, wave hello.', []), ('The robots quickly lauter seams, wave hello.', []), ('Do not just lauter the seam, wave hello.', ['wave()']), ('Do not now lauter the seam, wave hello.', ['wave()']), ('Grab the red block near the glass lauter bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children lauter hides, wave hello.', []), ('The robots do lauter hides, wave hello.', []), ('Do not grab the block, wave or lauter the wall, stand up.', []), ('The robots often lauter seams, wave hello.', []), ('The robots together lauter seams, wave hello.', [])])
def test_lauter_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
