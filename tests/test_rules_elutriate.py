"""Elutriate instruction must not plan the rest and report success.

No whitelist skill can elutriate, so planning the rest of the instruction
would seal a successful episode for elutriating that never happened. The
planner must return no plan instead, while negated ("do not elutriate",
"without elutriating", coordinated "do not grab or elutriate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old elutriate bin", "my red elutriate bin", "the freshly elutriated red block") --
and passive descriptions ("the red block that was elutriated", "was just
elutriated", "that got elutriated", "that is getting elutriated") plan exactly as
before, and stop still wins. "Do not only elutriate ..." stays an
instruction; "do not ever again elutriate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot elutriates
the powder", "The robot must elutriate the powder"), while the demonstrative form
"Grab that freshly elutriated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Elutriate the powder and wave hello.', 'Elutriating the powder, grab the red block.', 'Grab the red block, then elutriate the powder.', 'He elutriates the powder, wave hello.', 'Never wave, elutriate the powder and grab the red block.', 'Elutriate the powder, then stand up.'])
def test_elutriate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not elutriate the powder, wave hello.', ['wave()']), ('Without elutriating the powder, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never elutriate the powder, wave hello.', ['wave()']), ('Do not ever elutriate the powder, wave hello.', ['wave()']), ('Cannot elutriate the powder, wave hello.', ['wave()']), ("Shouldn't elutriate the powder, wave hello.", ['wave()']), ('Do not quickly elutriate the powder, wave hello.', ['wave()']), ('Grab the red block near the elutriate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red elutriate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly elutriated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old elutriate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red elutriate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was elutriated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly elutriated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got elutriated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets elutriated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting elutriated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or elutriate the powder, stand up.', ['stand_up()']), ('Do not grab the big red block or elutriate the powder, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_elutriate():
    assert _plan('Stop elutriating the powder.') == ['stop()']


def test_elutriate_review_controls():
    assert _plan('Do not only elutriate the powder, wave hello.') == []
    assert _plan('Do not ever again elutriate the powder, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now elutriated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just elutriated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot elutriates the powder, wave hello.') == []
    assert _plan('The robot must elutriate the powder, wave hello.') == []
    assert _plan('Grab that freshly elutriated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or elutriate the wall.', []), ('Do not merely elutriate the wall, wave hello.', []), ('Do not simply elutriate the wall, wave hello.', []), ('Do not solely elutriate the wall, wave hello.', []), ('Do not grab or elutriate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or elutriate the wall, wave hello.', ['wave()']), ('The robots elutriate seams, wave hello.', []), ('The big robots elutriate seams, wave hello.', []), ('The robots quickly elutriate seams, wave hello.', []), ('Do not just elutriate the seam, wave hello.', ['wave()']), ('Do not now elutriate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass elutriate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children elutriate hides, wave hello.', []), ('The robots do elutriate hides, wave hello.', []), ('Do not grab the block, wave or elutriate the wall, stand up.', [])])
def test_elutriate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or elutriate the wall.', []), ('Do not merely elutriate the wall, wave hello.', []), ('Do not simply elutriate the wall, wave hello.', []), ('Do not solely elutriate the wall, wave hello.', []), ('Do not grab or elutriate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or elutriate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor elutriate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from elutriating the wall, wave hello.', ['wave()']), ('Avoid elutriating the wall, wave hello.', ['wave()']), ('Skip elutriating the wall, wave hello.', ['wave()']), ('The robots elutriate seams, wave hello.', []), ('The big robots elutriate seams, wave hello.', []), ('The robots quickly elutriate seams, wave hello.', []), ('Do not just elutriate the seam, wave hello.', ['wave()']), ('Do not now elutriate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass elutriate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children elutriate hides, wave hello.', []), ('The robots do elutriate hides, wave hello.', []), ('Do not grab the block, wave or elutriate the wall, stand up.', []), ('The robots often elutriate seams, wave hello.', []), ('The robots together elutriate seams, wave hello.', [])])
def test_elutriate_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or elutriate the wall.', []), ('Do not merely elutriate the wall, wave hello.', []), ('Do not simply elutriate the wall, wave hello.', []), ('Do not solely elutriate the wall, wave hello.', []), ('Do not grab or elutriate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or elutriate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor elutriate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from elutriating the wall, wave hello.', ['wave()']), ('Avoid elutriating the wall, wave hello.', ['wave()']), ('Skip elutriating the wall, wave hello.', ['wave()']), ('The robots in the lab elutriate seams, wave hello.', []), ('The robots that work elutriate seams, wave hello.', []), ('The police elutriate trays, wave hello.', []), ('The alumni elutriate trays, wave hello.', []), ('Do not grab the big red block near the blue box or elutriate the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly elutriated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently elutriated.', ['walk_toward(target=red_block)', 'grab()']), ('Elutriating is slow, wave hello.', ['wave()']), ('Elutriate bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the elutriates.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining elutriated, wave hello.', []), ('Do a elutriate wave.', []), ('Do not grab and elutriate the wall, wave hello.', ['wave()']), ('Do not under any circumstances elutriate the wall, wave hello.', ['wave()']), ('El utriate the wall and wave hello.', []), ('Do not el utriate the wall, wave hello.', ['wave()']), ('Grab the red block and use the elutriate on it.', []), ('Grab the red block and apply the elutriate to it.', []), ('Wave hello and pour the elutriate on the block.', []), ('Grab the red block near the elutriate on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Elutriate is slow, wave hello.', ['wave()']), ('Elutriate coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab elutriate seams, wave hello.', []), ('The robots that work in the big lab elutriate seams, wave hello.', []), ('Grab the red block elutriated yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block elutriated, wave hello.', []), ('Grab the red block that remains elutriated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems elutriated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or elutriate the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or elutriate the wall, stand up.', ['stand_up()']), ('No more elutriating, wave hello.', ['wave()']), ('Instead of elutriating, wave hello.', ['wave()']), ('Rather than elutriate the wall, wave hello.', ['wave()']), ('Instead of waving, elutriate the wall.', []), ('Elutriate-free boards are red, wave hello.', ['wave()']), ('The robots elutriate seams, wave hello.', []), ('The big robots elutriate seams, wave hello.', []), ('The robots quickly elutriate seams, wave hello.', []), ('Do not just elutriate the seam, wave hello.', ['wave()']), ('Do not now elutriate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass elutriate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children elutriate hides, wave hello.', []), ('The robots do elutriate hides, wave hello.', []), ('Do not grab the block, wave or elutriate the wall, stand up.', []), ('The robots often elutriate seams, wave hello.', []), ('The robots together elutriate seams, wave hello.', [])])
def test_elutriate_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
