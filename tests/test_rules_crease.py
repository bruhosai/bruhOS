"""Crease instruction must not plan the rest and report success.

No whitelist skill can crease, so planning the rest of the instruction
would seal a successful episode for creasing that never happened. The
planner must return no plan instead, while negated ("do not crease",
"without creasing", coordinated "do not grab or crease"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old crease bin", "my red crease bin", "the freshly creased red block") --
and passive descriptions ("the red block that was creased", "was just
creased", "that got creased", "that is getting creased") plan exactly as
before, and stop still wins. "Do not only crease ..." stays an
instruction; "do not ever again crease ..." does not. The noun
exemption never covers a subject verb phrase ("The robot creases
the sheet", "The robot must crease the sheet"), while the demonstrative form
"Grab that freshly creased red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crease the sheet and wave hello.', 'Creasing the sheet, grab the red block.', 'Grab the red block, then crease the sheet.', 'He creases the sheet, wave hello.', 'Never wave, crease the sheet and grab the red block.', 'Crease the sheet, then stand up.'])
def test_crease_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crease the sheet, wave hello.', ['wave()']), ('Without creasing the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crease the sheet, wave hello.', ['wave()']), ('Do not ever crease the sheet, wave hello.', ['wave()']), ('Cannot crease the sheet, wave hello.', ['wave()']), ("Shouldn't crease the sheet, wave hello.", ['wave()']), ('Do not quickly crease the sheet, wave hello.', ['wave()']), ('Grab the red block near the crease bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red crease bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly creased red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old crease bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red crease bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was creased.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly creased.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got creased.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets creased every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting creased.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or crease the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or crease the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crease():
    assert _plan('Stop creasing the sheet.') == ['stop()']


def test_crease_review_controls():
    assert _plan('Do not only crease the sheet, wave hello.') == []
    assert _plan('Do not ever again crease the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now creased.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just creased.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot creases the sheet, wave hello.') == []
    assert _plan('The robot must crease the sheet, wave hello.') == []
    assert _plan('Grab that freshly creased red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or crease the wall.', []), ('Do not merely crease the wall, wave hello.', []), ('Do not simply crease the wall, wave hello.', []), ('Do not solely crease the wall, wave hello.', []), ('Do not grab or crease the wall, wave hello.', ['wave()']), ('Do not grab the big red block or crease the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor crease the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from creasing the wall, wave hello.', ['wave()']), ('Avoid creasing the wall, wave hello.', ['wave()']), ('Skip creasing the wall, wave hello.', ['wave()']), ('The robots in the lab crease seams, wave hello.', []), ('The robots that work crease seams, wave hello.', []), ('The police crease trays, wave hello.', []), ('The alumni crease trays, wave hello.', []), ('Do not grab the big red block near the blue box or crease the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly creased.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently creased.', ['walk_toward(target=red_block)', 'grab()']), ('Creasing is slow, wave hello.', ['wave()']), ('Crease bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots crease seams, wave hello.', []), ('The big robots crease seams, wave hello.', []), ('The robots quickly crease seams, wave hello.', []), ('Do not just crease the seam, wave hello.', ['wave()']), ('Do not now crease the seam, wave hello.', ['wave()']), ('Grab the red block near the glass crease bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children crease hides, wave hello.', []), ('The robots do crease hides, wave hello.', []), ('Do not grab the block, wave or crease the wall, stand up.', []), ('The robots often crease seams, wave hello.', []), ('The robots together crease seams, wave hello.', [])])
def test_crease_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
