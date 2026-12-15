"""Stencil instruction must not plan the rest and report success.

No whitelist skill can stencil, so planning the rest of the instruction
would seal a successful episode for stenciling that never happened. The
planner must return no plan instead, while negated ("do not stencil",
"without stenciling", coordinated "do not grab or stencil"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old stencil bin", "my red stencil bin", "the freshly stenciled red block") --
and passive descriptions ("the red block that was stenciled", "was just
stenciled", "that got stenciled", "that is getting stenciled") plan exactly as
before, and stop still wins. "Do not only stencil ..." stays an
instruction; "do not ever again stencil ..." does not. The noun
exemption never covers a subject verb phrase ("The robot stencils
the cloth", "The robot must stencil the cloth"), while the demonstrative form
"Grab that freshly stenciled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stencil the cloth and wave hello.', 'Stenciling the cloth, grab the red block.', 'Grab the red block, then stencil the cloth.', 'He stencils the cloth, wave hello.', 'Never wave, stencil the cloth and grab the red block.', 'Stencil the cloth, then stand up.'])
def test_stencil_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stencil the cloth, wave hello.', ['wave()']), ('Without stenciling the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stencil the cloth, wave hello.', ['wave()']), ('Do not ever stencil the cloth, wave hello.', ['wave()']), ('Cannot stencil the cloth, wave hello.', ['wave()']), ("Shouldn't stencil the cloth, wave hello.", ['wave()']), ('Do not quickly stencil the cloth, wave hello.', ['wave()']), ('Grab the red block near the stencil bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red stencil bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly stenciled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old stencil bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red stencil bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets stenciled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or stencil the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or stencil the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stencil():
    assert _plan('Stop stenciling the cloth.') == ['stop()']


def test_stencil_review_controls():
    assert _plan('Do not only stencil the cloth, wave hello.') == []
    assert _plan('Do not ever again stencil the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now stenciled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just stenciled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot stencils the cloth, wave hello.') == []
    assert _plan('The robot must stencil the cloth, wave hello.') == []
    assert _plan('Grab that freshly stenciled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or stencil the wall.', []), ('Do not merely stencil the wall, wave hello.', []), ('Do not simply stencil the wall, wave hello.', []), ('Do not solely stencil the wall, wave hello.', []), ('Grab the red block, neither wave nor stencil the wall.', ['wave()']), ('Refrain from stenciling the wall, wave hello.', ['wave()']), ('Avoid stenciling the wall, wave hello.', ['wave()']), ('Skip stenciling the wall, wave hello.', ['wave()']), ('The robots in the lab stencil seams, wave hello.', []), ('The robots that work stencil seams, wave hello.', []), ('The police stencil trays, wave hello.', []), ('The alumni stencil trays, wave hello.', []), ('Do not grab the big red block near the blue box or stencil the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Stenciling is slow, wave hello.', ['wave()']), ('Stencil bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots stencil seams, wave hello.', []), ('The big robots stencil seams, wave hello.', []), ('The robots quickly stencil seams, wave hello.', []), ('Do not just stencil the seam, wave hello.', ['wave()']), ('Do not now stencil the seam, wave hello.', ['wave()']), ('Grab the red block near the glass stencil bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children stencil hides, wave hello.', []), ('The robots do stencil hides, wave hello.', []), ('Do not grab the block, wave or stencil the wall, stand up.', []), ('The robots often stencil seams, wave hello.', []), ('The robots together stencil seams, wave hello.', [])])
def test_stencil_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or stencil the wall.', []), ('Do not merely stencil the wall, wave hello.', []), ('Do not simply stencil the wall, wave hello.', []), ('Do not solely stencil the wall, wave hello.', []), ('Do not grab or stencil the wall, wave hello.', ['wave()']), ('Do not grab the big red block or stencil the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor stencil the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from stenciling the wall, wave hello.', ['wave()']), ('Avoid stenciling the wall, wave hello.', ['wave()']), ('Skip stenciling the wall, wave hello.', ['wave()']), ('The robots in the lab stencil seams, wave hello.', []), ('The robots that work stencil seams, wave hello.', []), ('The police stencil trays, wave hello.', []), ('The alumni stencil trays, wave hello.', []), ('Do not grab the big red block near the blue box or stencil the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Stenciling is slow, wave hello.', ['wave()']), ('Stencil bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the stencils.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining stenciled, wave hello.', []), ('Do a stencil wave.', []), ('Do not grab and stencil the wall, wave hello.', ['wave()']), ('Do not under any circumstances stencil the wall, wave hello.', ['wave()']), ('St encil the wall and wave hello.', []), ('Do not st encil the wall, wave hello.', ['wave()']), ('Grab the red block and use the stencil on it.', []), ('Grab the red block and apply the stencil to it.', []), ('Wave hello and pour the stencil on the block.', []), ('Grab the red block near the stencil on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Stencil is slow, wave hello.', ['wave()']), ('Stencil coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab stencil seams, wave hello.', []), ('The robots that work in the big lab stencil seams, wave hello.', []), ('Grab the red block stenciled yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block stenciled, wave hello.', []), ('Grab the red block that remains stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems stenciled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or stencil the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or stencil the wall, stand up.', ['stand_up()']), ('No more stenciling, wave hello.', ['wave()']), ('Instead of stenciling, wave hello.', ['wave()']), ('Rather than stencil the wall, wave hello.', ['wave()']), ('Instead of waving, stencil the wall.', []), ('Stencil-free boards are red, wave hello.', ['wave()']), ('Stencilling the wall, wave hello.', []), ('Grab the red block that was stencilled.', ['walk_toward(target=red_block)', 'grab()']), ('The robots stencil seams, wave hello.', []), ('The big robots stencil seams, wave hello.', []), ('The robots quickly stencil seams, wave hello.', []), ('Do not just stencil the seam, wave hello.', ['wave()']), ('Do not now stencil the seam, wave hello.', ['wave()']), ('Grab the red block near the glass stencil bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children stencil hides, wave hello.', []), ('The robots do stencil hides, wave hello.', []), ('Do not grab the block, wave or stencil the wall, stand up.', []), ('The robots often stencil seams, wave hello.', []), ('The robots together stencil seams, wave hello.', [])])
def test_stencil_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
