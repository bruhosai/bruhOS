"""Macerate instruction must not plan the rest and report success.

No whitelist skill can macerate, so planning the rest of the instruction
would seal a successful episode for macerating that never happened. The
planner must return no plan instead, while negated ("do not macerate",
"without macerating", coordinated "do not grab or macerate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old macerate bin", "my red macerate bin", "the freshly macerated red block") --
and passive descriptions ("the red block that was macerated", "was just
macerated", "that got macerated", "that is getting macerated") plan exactly as
before, and stop still wins. "Do not only macerate ..." stays an
instruction; "do not ever again macerate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot macerates
the herbs", "The robot must macerate the herbs"), while the demonstrative form
"Grab that freshly macerated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Macerate the herbs and wave hello.', 'Macerating the herbs, grab the red block.', 'Grab the red block, then macerate the herbs.', 'He macerates the herbs, wave hello.', 'Never wave, macerate the herbs and grab the red block.', 'Macerate the herbs, then stand up.'])
def test_macerate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not macerate the herbs, wave hello.', ['wave()']), ('Without macerating the herbs, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never macerate the herbs, wave hello.', ['wave()']), ('Do not ever macerate the herbs, wave hello.', ['wave()']), ('Cannot macerate the herbs, wave hello.', ['wave()']), ("Shouldn't macerate the herbs, wave hello.", ['wave()']), ('Do not quickly macerate the herbs, wave hello.', ['wave()']), ('Grab the red block near the macerate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red macerate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly macerated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old macerate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red macerate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was macerated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly macerated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got macerated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets macerated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting macerated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or macerate the herbs, stand up.', ['stand_up()']), ('Do not grab the big red block or macerate the herbs, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_macerate():
    assert _plan('Stop macerating the herbs.') == ['stop()']


def test_macerate_review_controls():
    assert _plan('Do not only macerate the herbs, wave hello.') == []
    assert _plan('Do not ever again macerate the herbs, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now macerated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just macerated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot macerates the herbs, wave hello.') == []
    assert _plan('The robot must macerate the herbs, wave hello.') == []
    assert _plan('Grab that freshly macerated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or macerate the wall.', []), ('Do not merely macerate the wall, wave hello.', []), ('Do not simply macerate the wall, wave hello.', []), ('Do not solely macerate the wall, wave hello.', []), ('Do not grab or macerate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or macerate the wall, wave hello.', ['wave()']), ('The robots macerate seams, wave hello.', []), ('The big robots macerate seams, wave hello.', []), ('The robots quickly macerate seams, wave hello.', []), ('Do not just macerate the seam, wave hello.', ['wave()']), ('Do not now macerate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass macerate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children macerate hides, wave hello.', []), ('The robots do macerate hides, wave hello.', []), ('Do not grab the block, wave or macerate the wall, stand up.', [])])
def test_macerate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or macerate the wall.', []), ('Do not merely macerate the wall, wave hello.', []), ('Do not simply macerate the wall, wave hello.', []), ('Do not solely macerate the wall, wave hello.', []), ('Do not grab or macerate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or macerate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor macerate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from macerating the wall, wave hello.', ['wave()']), ('Avoid macerating the wall, wave hello.', ['wave()']), ('Skip macerating the wall, wave hello.', ['wave()']), ('The robots macerate seams, wave hello.', []), ('The big robots macerate seams, wave hello.', []), ('The robots quickly macerate seams, wave hello.', []), ('Do not just macerate the seam, wave hello.', ['wave()']), ('Do not now macerate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass macerate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children macerate hides, wave hello.', []), ('The robots do macerate hides, wave hello.', []), ('Do not grab the block, wave or macerate the wall, stand up.', []), ('The robots often macerate seams, wave hello.', []), ('The robots together macerate seams, wave hello.', [])])
def test_macerate_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or macerate the wall.', []), ('Do not merely macerate the wall, wave hello.', []), ('Do not simply macerate the wall, wave hello.', []), ('Do not solely macerate the wall, wave hello.', []), ('Do not grab or macerate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or macerate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor macerate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from macerating the wall, wave hello.', ['wave()']), ('Avoid macerating the wall, wave hello.', ['wave()']), ('Skip macerating the wall, wave hello.', ['wave()']), ('The robots in the lab macerate seams, wave hello.', []), ('The robots that work macerate seams, wave hello.', []), ('The police macerate trays, wave hello.', []), ('The alumni macerate trays, wave hello.', []), ('Do not grab the big red block near the blue box or macerate the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly macerated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently macerated.', ['walk_toward(target=red_block)', 'grab()']), ('Macerating is slow, wave hello.', ['wave()']), ('Macerate bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the macerates.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining macerated, wave hello.', []), ('Do a macerate wave.', []), ('Do not grab and macerate the wall, wave hello.', ['wave()']), ('Do not under any circumstances macerate the wall, wave hello.', ['wave()']), ('Ma cerate the wall and wave hello.', []), ('Do not ma cerate the wall, wave hello.', ['wave()']), ('Grab the red block and use the macerate on it.', []), ('Grab the red block and apply the macerate to it.', []), ('Wave hello and pour the macerate on the block.', []), ('Grab the red block near the macerate on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Macerate is slow, wave hello.', ['wave()']), ('Macerate coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab macerate seams, wave hello.', []), ('The robots that work in the big lab macerate seams, wave hello.', []), ('Grab the red block macerated yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block macerated, wave hello.', []), ('Grab the red block that remains macerated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems macerated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or macerate the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or macerate the wall, stand up.', ['stand_up()']), ('No more macerating, wave hello.', ['wave()']), ('Instead of macerating, wave hello.', ['wave()']), ('Rather than macerate the wall, wave hello.', ['wave()']), ('Instead of waving, macerate the wall.', []), ('Macerate-free boards are red, wave hello.', ['wave()']), ('Macerating the board is slow, wave hello.', ['wave()']), ('Macerating seams takes time, wave hello.', ['wave()']), ('Macerating the board, grab the red block.', []), ('Mac-erate the wall and wave hello.', []), ('Grab the red block macerated yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block macerated, wave hello.', []), ('The robots macerate seams, wave hello.', []), ('The big robots macerate seams, wave hello.', []), ('The robots quickly macerate seams, wave hello.', []), ('Do not just macerate the seam, wave hello.', ['wave()']), ('Do not now macerate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass macerate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children macerate hides, wave hello.', []), ('The robots do macerate hides, wave hello.', []), ('Do not grab the block, wave or macerate the wall, stand up.', []), ('The robots often macerate seams, wave hello.', []), ('The robots together macerate seams, wave hello.', [])])
def test_macerate_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
