"""Pug instruction must not plan the rest and report success.

No whitelist skill can pug, so planning the rest of the instruction
would seal a successful episode for pugging that never happened. The
planner must return no plan instead, while negated ("do not pug",
"without pugging", coordinated "do not grab or pug"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old pug bin", "my red pug bin", "the freshly pugged red block") --
and passive descriptions ("the red block that was pugged", "was just
pugged", "that got pugged", "that is getting pugged") plan exactly as
before, and stop still wins. "Do not only pug ..." stays an
instruction; "do not ever again pug ..." does not. The noun
exemption never covers a subject verb phrase ("The robot pugs
the clay", "The robot must pug the clay"), while the demonstrative form
"Grab that freshly pugged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pug the clay and wave hello.', 'Pugging the clay, grab the red block.', 'Grab the red block, then pug the clay.', 'He pugs the clay, wave hello.', 'Never wave, pug the clay and grab the red block.', 'Pug the clay, then stand up.'])
def test_pug_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pug the clay, wave hello.', ['wave()']), ('Without pugging the clay, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pug the clay, wave hello.', ['wave()']), ('Do not ever pug the clay, wave hello.', ['wave()']), ('Cannot pug the clay, wave hello.', ['wave()']), ("Shouldn't pug the clay, wave hello.", ['wave()']), ('Do not quickly pug the clay, wave hello.', ['wave()']), ('Grab the red block near the pug bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pug bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly pugged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old pug bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pug bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was pugged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly pugged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got pugged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets pugged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting pugged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pug the clay, stand up.', ['stand_up()']), ('Do not grab the big red block or pug the clay, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pug():
    assert _plan('Stop pugging the clay.') == ['stop()']


def test_pug_review_controls():
    assert _plan('Do not only pug the clay, wave hello.') == []
    assert _plan('Do not ever again pug the clay, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now pugged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just pugged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot pugs the clay, wave hello.') == []
    assert _plan('The robot must pug the clay, wave hello.') == []
    assert _plan('Grab that freshly pugged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pug the wall.', []), ('Do not merely pug the wall, wave hello.', []), ('Do not simply pug the wall, wave hello.', []), ('Do not solely pug the wall, wave hello.', []), ('Do not grab or pug the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pug the wall, wave hello.', ['wave()']), ('The robots pug seams, wave hello.', []), ('The big robots pug seams, wave hello.', []), ('The robots quickly pug seams, wave hello.', []), ('Do not just pug the seam, wave hello.', ['wave()']), ('Do not now pug the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pug bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children pug hides, wave hello.', []), ('The robots do pug hides, wave hello.', []), ('Do not grab the block, wave or pug the wall, stand up.', [])])
def test_pug_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pug the wall.', []), ('Do not merely pug the wall, wave hello.', []), ('Do not simply pug the wall, wave hello.', []), ('Do not solely pug the wall, wave hello.', []), ('Do not grab or pug the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pug the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor pug the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from pugging the wall, wave hello.', ['wave()']), ('Avoid pugging the wall, wave hello.', ['wave()']), ('Skip pugging the wall, wave hello.', ['wave()']), ('The robots pug seams, wave hello.', []), ('The big robots pug seams, wave hello.', []), ('The robots quickly pug seams, wave hello.', []), ('Do not just pug the seam, wave hello.', ['wave()']), ('Do not now pug the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pug bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children pug hides, wave hello.', []), ('The robots do pug hides, wave hello.', []), ('Do not grab the block, wave or pug the wall, stand up.', []), ('The robots often pug seams, wave hello.', []), ('The robots together pug seams, wave hello.', [])])
def test_pug_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pug the wall.', []), ('Do not merely pug the wall, wave hello.', []), ('Do not simply pug the wall, wave hello.', []), ('Do not solely pug the wall, wave hello.', []), ('Do not grab or pug the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pug the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor pug the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from pugging the wall, wave hello.', ['wave()']), ('Avoid pugging the wall, wave hello.', ['wave()']), ('Skip pugging the wall, wave hello.', ['wave()']), ('The robots in the lab pug seams, wave hello.', []), ('The robots that work pug seams, wave hello.', []), ('The police pug trays, wave hello.', []), ('The alumni pug trays, wave hello.', []), ('Do not grab the big red block near the blue box or pug the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly pugged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently pugged.', ['walk_toward(target=red_block)', 'grab()']), ('Pugging is slow, wave hello.', ['wave()']), ('Pug bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the pugs.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining pugged, wave hello.', []), ('Do a pug wave.', []), ('Do not grab and pug the wall, wave hello.', ['wave()']), ('Do not under any circumstances pug the wall, wave hello.', ['wave()']), ('Pu g the wall and wave hello.', []), ('Do not pu g the wall, wave hello.', ['wave()']), ('Grab the red block and use the pug on it.', []), ('Grab the red block and apply the pug to it.', []), ('Wave hello and pour the pug on the block.', []), ('Grab the red block near the pug on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Pug is slow, wave hello.', ['wave()']), ('Pug coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab pug seams, wave hello.', []), ('The robots that work in the big lab pug seams, wave hello.', []), ('Grab the red block pugged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block pugged, wave hello.', []), ('Grab the red block that remains pugged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems pugged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or pug the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or pug the wall, stand up.', ['stand_up()']), ('No more pugging, wave hello.', ['wave()']), ('Instead of pugging, wave hello.', ['wave()']), ('Rather than pug the wall, wave hello.', ['wave()']), ('Instead of waving, pug the wall.', []), ('Pug-free boards are red, wave hello.', ['wave()']), ('Pugging the board is slow, wave hello.', ['wave()']), ('Pugging seams takes time, wave hello.', ['wave()']), ('Pugging the board, grab the red block.', []), ('Pug- the wall and wave hello.', []), ('Grab the red block pugged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block pugged, wave hello.', []), ('The robots pug seams, wave hello.', []), ('The big robots pug seams, wave hello.', []), ('The robots quickly pug seams, wave hello.', []), ('Do not just pug the seam, wave hello.', ['wave()']), ('Do not now pug the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pug bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children pug hides, wave hello.', []), ('The robots do pug hides, wave hello.', []), ('Do not grab the block, wave or pug the wall, stand up.', []), ('The robots often pug seams, wave hello.', []), ('The robots together pug seams, wave hello.', [])])
def test_pug_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
