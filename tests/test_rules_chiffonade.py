"""Chiffonade instruction must not plan the rest and report success.

No whitelist skill can chiffonade, so planning the rest of the instruction
would seal a successful episode for chiffonading that never happened. The
planner must return no plan instead, while negated ("do not chiffonade",
"without chiffonading", coordinated "do not grab or chiffonade"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old chiffonade bin", "my red chiffonade bin", "the freshly chiffonaded red block") --
and passive descriptions ("the red block that was chiffonaded", "was just
chiffonaded", "that got chiffonaded", "that is getting chiffonaded") plan exactly as
before, and stop still wins. "Do not only chiffonade ..." stays an
instruction; "do not ever again chiffonade ..." does not. The noun
exemption never covers a subject verb phrase ("The robot chiffonades
the basil", "The robot must chiffonade the basil"), while the demonstrative form
"Grab that freshly chiffonaded red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chiffonade the basil and wave hello.', 'Chiffonading the basil, grab the red block.', 'Grab the red block, then chiffonade the basil.', 'He chiffonades the basil, wave hello.', 'Never wave, chiffonade the basil and grab the red block.', 'Chiffonade the basil, then stand up.'])
def test_chiffonade_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chiffonade the basil, wave hello.', ['wave()']), ('Without chiffonading the basil, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chiffonade the basil, wave hello.', ['wave()']), ('Do not ever chiffonade the basil, wave hello.', ['wave()']), ('Cannot chiffonade the basil, wave hello.', ['wave()']), ("Shouldn't chiffonade the basil, wave hello.", ['wave()']), ('Do not quickly chiffonade the basil, wave hello.', ['wave()']), ('Grab the red block near the chiffonade bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chiffonade bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chiffonaded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old chiffonade bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red chiffonade bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chiffonaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chiffonaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got chiffonaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets chiffonaded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting chiffonaded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or chiffonade the basil, stand up.', ['stand_up()']), ('Do not grab the big red block or chiffonade the basil, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chiffonade():
    assert _plan('Stop chiffonading the basil.') == ['stop()']


def test_chiffonade_review_controls():
    assert _plan('Do not only chiffonade the basil, wave hello.') == []
    assert _plan('Do not ever again chiffonade the basil, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now chiffonaded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just chiffonaded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot chiffonades the basil, wave hello.') == []
    assert _plan('The robot must chiffonade the basil, wave hello.') == []
    assert _plan('Grab that freshly chiffonaded red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chiffonade the wall.', []), ('Do not merely chiffonade the wall, wave hello.', []), ('Do not simply chiffonade the wall, wave hello.', []), ('Do not grab or chiffonade the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chiffonade the wall, wave hello.', ['wave()']), ('The robots chiffonade seams, wave hello.', []), ('The big robots chiffonade seams, wave hello.', []), ('The robots quickly chiffonade seams, wave hello.', []), ('Do not just chiffonade the seam, wave hello.', ['wave()']), ('Do not now chiffonade the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chiffonade bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_chiffonade_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
