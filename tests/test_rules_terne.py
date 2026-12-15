"""Terne instruction must not plan the rest and report success.

No whitelist skill can terne, so planning the rest of the instruction
would seal a successful episode for terning that never happened. The
planner must return no plan instead, while negated ("do not terne",
"without terning", coordinated "do not grab or terne"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old terne bin", "my red terne bin", "the freshly terned red block") --
and passive descriptions ("the red block that was terned", "was just
terned", "that got terned", "that is getting terned") plan exactly as
before, and stop still wins. "Do not only terne ..." stays an
instruction; "do not ever again terne ..." does not. The noun
exemption never covers a subject verb phrase ("The robot ternes
the sheet", "The robot must terne the sheet"), while the demonstrative form
"Grab that freshly terned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Terne the sheet and wave hello.', 'Terning the sheet, grab the red block.', 'Grab the red block, then terne the sheet.', 'He ternes the sheet, wave hello.', 'Never wave, terne the sheet and grab the red block.', 'Terne the sheet, then stand up.'])
def test_terne_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not terne the sheet, wave hello.', ['wave()']), ('Without terning the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never terne the sheet, wave hello.', ['wave()']), ('Do not ever terne the sheet, wave hello.', ['wave()']), ('Cannot terne the sheet, wave hello.', ['wave()']), ("Shouldn't terne the sheet, wave hello.", ['wave()']), ('Do not quickly terne the sheet, wave hello.', ['wave()']), ('Grab the red block near the terne bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red terne bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly terned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old terne bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red terne bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was terned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly terned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got terned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets terned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting terned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or terne the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or terne the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_terne():
    assert _plan('Stop terning the sheet.') == ['stop()']


def test_terne_review_controls():
    assert _plan('Do not only terne the sheet, wave hello.') == []
    assert _plan('Do not ever again terne the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now terned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just terned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot ternes the sheet, wave hello.') == []
    assert _plan('The robot must terne the sheet, wave hello.') == []
    assert _plan('Grab that freshly terned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or terne the wall.', []), ('Do not merely terne the wall, wave hello.', []), ('Do not simply terne the wall, wave hello.', []), ('Do not solely terne the wall, wave hello.', []), ('Do not grab or terne the wall, wave hello.', ['wave()']), ('Do not grab the big red block or terne the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor terne the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from terning the wall, wave hello.', ['wave()']), ('Avoid terning the wall, wave hello.', ['wave()']), ('Skip terning the wall, wave hello.', ['wave()']), ('The robots in the lab terne seams, wave hello.', []), ('The robots that work terne seams, wave hello.', []), ('The police terne trays, wave hello.', []), ('The alumni terne trays, wave hello.', []), ('Do not grab the big red block near the blue box or terne the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly terned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently terned.', ['walk_toward(target=red_block)', 'grab()']), ('Terning is slow, wave hello.', ['wave()']), ('Terne bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the ternes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining terned, wave hello.', []), ('Do a terne wave.', []), ('Do not grab and terne the wall, wave hello.', ['wave()']), ('Do not under any circumstances terne the wall, wave hello.', ['wave()']), ('Te rne the wall and wave hello.', []), ('Do not te rne the wall, wave hello.', ['wave()']), ('The robots terne seams, wave hello.', []), ('The big robots terne seams, wave hello.', []), ('The robots quickly terne seams, wave hello.', []), ('Do not just terne the seam, wave hello.', ['wave()']), ('Do not now terne the seam, wave hello.', ['wave()']), ('Grab the red block near the glass terne bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children terne hides, wave hello.', []), ('The robots do terne hides, wave hello.', []), ('Do not grab the block, wave or terne the wall, stand up.', []), ('The robots often terne seams, wave hello.', []), ('The robots together terne seams, wave hello.', [])])
def test_terne_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
