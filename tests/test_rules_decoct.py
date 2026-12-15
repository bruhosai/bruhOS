"""Decoct instruction must not plan the rest and report success.

No whitelist skill can decoct, so planning the rest of the instruction
would seal a successful episode for decocting that never happened. The
planner must return no plan instead, while negated ("do not decoct",
"without decocting", coordinated "do not grab or decoct"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old decoct bin", "my red decoct bin", "the freshly decocted red block") --
and passive descriptions ("the red block that was decocted", "was just
decocted", "that got decocted", "that is getting decocted") plan exactly as
before, and stop still wins. "Do not only decoct ..." stays an
instruction; "do not ever again decoct ..." does not. The noun
exemption never covers a subject verb phrase ("The robot decocts
the herbs", "The robot must decoct the herbs"), while the demonstrative form
"Grab that freshly decocted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Decoct the herbs and wave hello.', 'Decocting the herbs, grab the red block.', 'Grab the red block, then decoct the herbs.', 'He decocts the herbs, wave hello.', 'Never wave, decoct the herbs and grab the red block.', 'Decoct the herbs, then stand up.'])
def test_decoct_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not decoct the herbs, wave hello.', ['wave()']), ('Without decocting the herbs, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never decoct the herbs, wave hello.', ['wave()']), ('Do not ever decoct the herbs, wave hello.', ['wave()']), ('Cannot decoct the herbs, wave hello.', ['wave()']), ("Shouldn't decoct the herbs, wave hello.", ['wave()']), ('Do not quickly decoct the herbs, wave hello.', ['wave()']), ('Grab the red block near the decoct bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red decoct bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly decocted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old decoct bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red decoct bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was decocted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly decocted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got decocted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets decocted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting decocted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or decoct the herbs, stand up.', ['stand_up()']), ('Do not grab the big red block or decoct the herbs, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_decoct():
    assert _plan('Stop decocting the herbs.') == ['stop()']


def test_decoct_review_controls():
    assert _plan('Do not only decoct the herbs, wave hello.') == []
    assert _plan('Do not ever again decoct the herbs, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now decocted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just decocted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot decocts the herbs, wave hello.') == []
    assert _plan('The robot must decoct the herbs, wave hello.') == []
    assert _plan('Grab that freshly decocted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or decoct the wall.', []), ('Do not merely decoct the wall, wave hello.', []), ('Do not simply decoct the wall, wave hello.', []), ('Do not solely decoct the wall, wave hello.', []), ('Do not grab or decoct the wall, wave hello.', ['wave()']), ('Do not grab the big red block or decoct the wall, wave hello.', ['wave()']), ('The robots decoct seams, wave hello.', []), ('The big robots decoct seams, wave hello.', []), ('The robots quickly decoct seams, wave hello.', []), ('Do not just decoct the seam, wave hello.', ['wave()']), ('Do not now decoct the seam, wave hello.', ['wave()']), ('Grab the red block near the glass decoct bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children decoct hides, wave hello.', []), ('The robots do decoct hides, wave hello.', []), ('Do not grab the block, wave or decoct the wall, stand up.', [])])
def test_decoct_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or decoct the wall.', []), ('Do not merely decoct the wall, wave hello.', []), ('Do not simply decoct the wall, wave hello.', []), ('Do not solely decoct the wall, wave hello.', []), ('Do not grab or decoct the wall, wave hello.', ['wave()']), ('Do not grab the big red block or decoct the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor decoct the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from decocting the wall, wave hello.', ['wave()']), ('Avoid decocting the wall, wave hello.', ['wave()']), ('Skip decocting the wall, wave hello.', ['wave()']), ('The robots decoct seams, wave hello.', []), ('The big robots decoct seams, wave hello.', []), ('The robots quickly decoct seams, wave hello.', []), ('Do not just decoct the seam, wave hello.', ['wave()']), ('Do not now decoct the seam, wave hello.', ['wave()']), ('Grab the red block near the glass decoct bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children decoct hides, wave hello.', []), ('The robots do decoct hides, wave hello.', []), ('Do not grab the block, wave or decoct the wall, stand up.', []), ('The robots often decoct seams, wave hello.', []), ('The robots together decoct seams, wave hello.', [])])
def test_decoct_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or decoct the wall.', []), ('Do not merely decoct the wall, wave hello.', []), ('Do not simply decoct the wall, wave hello.', []), ('Do not solely decoct the wall, wave hello.', []), ('Do not grab or decoct the wall, wave hello.', ['wave()']), ('Do not grab the big red block or decoct the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor decoct the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from decocting the wall, wave hello.', ['wave()']), ('Avoid decocting the wall, wave hello.', ['wave()']), ('Skip decocting the wall, wave hello.', ['wave()']), ('The robots in the lab decoct seams, wave hello.', []), ('The robots that work decoct seams, wave hello.', []), ('The police decoct trays, wave hello.', []), ('The alumni decoct trays, wave hello.', []), ('Do not grab the big red block near the blue box or decoct the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly decocted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently decocted.', ['walk_toward(target=red_block)', 'grab()']), ('Decocting is slow, wave hello.', ['wave()']), ('Decoct bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the decocts.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining decocted, wave hello.', []), ('Do a decoct wave.', []), ('Do not grab and decoct the wall, wave hello.', ['wave()']), ('Do not under any circumstances decoct the wall, wave hello.', ['wave()']), ('De coct the wall and wave hello.', []), ('Do not de coct the wall, wave hello.', ['wave()']), ('Grab the red block and use the decoct on it.', []), ('Grab the red block and apply the decoct to it.', []), ('Wave hello and pour the decoct on the block.', []), ('Grab the red block near the decoct on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Decoct is slow, wave hello.', ['wave()']), ('Decoct coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab decoct seams, wave hello.', []), ('The robots that work in the big lab decoct seams, wave hello.', []), ('Grab the red block decocted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block decocted, wave hello.', []), ('Grab the red block that remains decocted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems decocted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or decoct the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or decoct the wall, stand up.', ['stand_up()']), ('No more decocting, wave hello.', ['wave()']), ('Instead of decocting, wave hello.', ['wave()']), ('Rather than decoct the wall, wave hello.', ['wave()']), ('Instead of waving, decoct the wall.', []), ('Decoct-free boards are red, wave hello.', ['wave()']), ('Decocting the board is slow, wave hello.', ['wave()']), ('Decocting seams takes time, wave hello.', ['wave()']), ('Decocting the board, grab the red block.', []), ('Dec-oct the wall and wave hello.', []), ('Grab the red block decocted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block decocted, wave hello.', []), ('The robots decoct seams, wave hello.', []), ('The big robots decoct seams, wave hello.', []), ('The robots quickly decoct seams, wave hello.', []), ('Do not just decoct the seam, wave hello.', ['wave()']), ('Do not now decoct the seam, wave hello.', ['wave()']), ('Grab the red block near the glass decoct bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children decoct hides, wave hello.', []), ('The robots do decoct hides, wave hello.', []), ('Do not grab the block, wave or decoct the wall, stand up.', []), ('The robots often decoct seams, wave hello.', []), ('The robots together decoct seams, wave hello.', [])])
def test_decoct_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
