"""Devitrify instruction must not plan the rest and report success.

No whitelist skill can devitrify, so planning the rest of the instruction
would seal a successful episode for devitrifying that never happened. The
planner must return no plan instead, while negated ("do not devitrify",
"without devitrifying", coordinated "do not grab or devitrify"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old devitrify bin", "my red devitrify bin", "the freshly devitrified red block") --
and passive descriptions ("the red block that was devitrified", "was just
devitrified", "that got devitrified", "that is getting devitrified") plan exactly as
before, and stop still wins. "Do not only devitrify ..." stays an
instruction; "do not ever again devitrify ..." does not. The noun
exemption never covers a subject verb phrase ("The robot devitrifies
the glass", "The robot must devitrify the glass"), while the demonstrative form
"Grab that freshly devitrified red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Devitrify the glass and wave hello.', 'Devitrifying the glass, grab the red block.', 'Grab the red block, then devitrify the glass.', 'He devitrifies the glass, wave hello.', 'Never wave, devitrify the glass and grab the red block.', 'Devitrify the glass, then stand up.'])
def test_devitrify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not devitrify the glass, wave hello.', ['wave()']), ('Without devitrifying the glass, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never devitrify the glass, wave hello.', ['wave()']), ('Do not ever devitrify the glass, wave hello.', ['wave()']), ('Cannot devitrify the glass, wave hello.', ['wave()']), ("Shouldn't devitrify the glass, wave hello.", ['wave()']), ('Do not quickly devitrify the glass, wave hello.', ['wave()']), ('Grab the red block near the devitrify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red devitrify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly devitrified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old devitrify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red devitrify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was devitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly devitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got devitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets devitrified every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting devitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or devitrify the glass, stand up.', ['stand_up()']), ('Do not grab the big red block or devitrify the glass, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_devitrify():
    assert _plan('Stop devitrifying the glass.') == ['stop()']


def test_devitrify_review_controls():
    assert _plan('Do not only devitrify the glass, wave hello.') == []
    assert _plan('Do not ever again devitrify the glass, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now devitrified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just devitrified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot devitrifies the glass, wave hello.') == []
    assert _plan('The robot must devitrify the glass, wave hello.') == []
    assert _plan('Grab that freshly devitrified red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or devitrify the wall.', []), ('Do not merely devitrify the wall, wave hello.', []), ('Do not simply devitrify the wall, wave hello.', []), ('Do not solely devitrify the wall, wave hello.', []), ('Do not grab or devitrify the wall, wave hello.', ['wave()']), ('Do not grab the big red block or devitrify the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor devitrify the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from devitrifying the wall, wave hello.', ['wave()']), ('Avoid devitrifying the wall, wave hello.', ['wave()']), ('Skip devitrifying the wall, wave hello.', ['wave()']), ('The robots in the lab devitrify seams, wave hello.', []), ('The robots that work devitrify seams, wave hello.', []), ('The police devitrify trays, wave hello.', []), ('The alumni devitrify trays, wave hello.', []), ('Do not grab the big red block near the blue box or devitrify the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly devitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently devitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Devitrifying is slow, wave hello.', ['wave()']), ('Devitrify bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the devitrifies.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining devitrified, wave hello.', []), ('Do a devitrify wave.', []), ('Do not grab and devitrify the wall, wave hello.', ['wave()']), ('Do not under any circumstances devitrify the wall, wave hello.', ['wave()']), ('De vitrify the wall and wave hello.', []), ('Do not de vitrify the wall, wave hello.', ['wave()']), ('Grab the red block and use the devitrify on it.', []), ('Grab the red block and apply the devitrify to it.', []), ('Wave hello and pour the devitrify on the block.', []), ('Grab the red block near the devitrify on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots devitrify seams, wave hello.', []), ('The big robots devitrify seams, wave hello.', []), ('The robots quickly devitrify seams, wave hello.', []), ('Do not just devitrify the seam, wave hello.', ['wave()']), ('Do not now devitrify the seam, wave hello.', ['wave()']), ('Grab the red block near the glass devitrify bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children devitrify hides, wave hello.', []), ('The robots do devitrify hides, wave hello.', []), ('Do not grab the block, wave or devitrify the wall, stand up.', []), ('The robots often devitrify seams, wave hello.', []), ('The robots together devitrify seams, wave hello.', [])])
def test_devitrify_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
