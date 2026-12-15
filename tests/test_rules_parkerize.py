"""Parkerize instruction must not plan the rest and report success.

No whitelist skill can parkerize, so planning the rest of the instruction
would seal a successful episode for parkerizing that never happened. The
planner must return no plan instead, while negated ("do not parkerize",
"without parkerizing", coordinated "do not grab or parkerize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old parkerize bin", "my red parkerize bin", "the freshly parkerized red block") --
and passive descriptions ("the red block that was parkerized", "was just
parkerized", "that got parkerized", "that is getting parkerized") plan exactly as
before, and stop still wins. "Do not only parkerize ..." stays an
instruction; "do not ever again parkerize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot parkerizes
the steel", "The robot must parkerize the steel"), while the demonstrative form
"Grab that freshly parkerized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Parkerize the steel and wave hello.', 'Parkerizing the steel, grab the red block.', 'Grab the red block, then parkerize the steel.', 'He parkerizes the steel, wave hello.', 'Never wave, parkerize the steel and grab the red block.', 'Parkerize the steel, then stand up.'])
def test_parkerize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not parkerize the steel, wave hello.', ['wave()']), ('Without parkerizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never parkerize the steel, wave hello.', ['wave()']), ('Do not ever parkerize the steel, wave hello.', ['wave()']), ('Cannot parkerize the steel, wave hello.', ['wave()']), ("Shouldn't parkerize the steel, wave hello.", ['wave()']), ('Do not quickly parkerize the steel, wave hello.', ['wave()']), ('Grab the red block near the parkerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red parkerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly parkerized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old parkerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red parkerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was parkerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly parkerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got parkerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets parkerized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting parkerized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or parkerize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or parkerize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_parkerize():
    assert _plan('Stop parkerizing the steel.') == ['stop()']


def test_parkerize_review_controls():
    assert _plan('Do not only parkerize the steel, wave hello.') == []
    assert _plan('Do not ever again parkerize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now parkerized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just parkerized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot parkerizes the steel, wave hello.') == []
    assert _plan('The robot must parkerize the steel, wave hello.') == []
    assert _plan('Grab that freshly parkerized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or parkerize the wall.', []), ('Do not merely parkerize the wall, wave hello.', []), ('Do not simply parkerize the wall, wave hello.', []), ('Do not solely parkerize the wall, wave hello.', []), ('Do not grab or parkerize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or parkerize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor parkerize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from parkerizing the wall, wave hello.', ['wave()']), ('Avoid parkerizing the wall, wave hello.', ['wave()']), ('Skip parkerizing the wall, wave hello.', ['wave()']), ('The robots in the lab parkerize seams, wave hello.', []), ('The robots that work parkerize seams, wave hello.', []), ('The police parkerize trays, wave hello.', []), ('The alumni parkerize trays, wave hello.', []), ('Do not grab the big red block near the blue box or parkerize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly parkerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently parkerized.', ['walk_toward(target=red_block)', 'grab()']), ('Parkerizing is slow, wave hello.', ['wave()']), ('Parkerize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the parkerizes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining parkerized, wave hello.', []), ('Do a parkerize wave.', []), ('Do not grab and parkerize the wall, wave hello.', ['wave()']), ('Do not under any circumstances parkerize the wall, wave hello.', ['wave()']), ('Pa rkerize the wall and wave hello.', []), ('Do not pa rkerize the wall, wave hello.', ['wave()']), ('Grab the red block and use the parkerize on it.', []), ('Grab the red block and apply the parkerize to it.', []), ('Wave hello and pour the parkerize on the block.', []), ('Grab the red block near the parkerize on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots parkerize seams, wave hello.', []), ('The big robots parkerize seams, wave hello.', []), ('The robots quickly parkerize seams, wave hello.', []), ('Do not just parkerize the seam, wave hello.', ['wave()']), ('Do not now parkerize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass parkerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children parkerize hides, wave hello.', []), ('The robots do parkerize hides, wave hello.', []), ('Do not grab the block, wave or parkerize the wall, stand up.', []), ('The robots often parkerize seams, wave hello.', []), ('The robots together parkerize seams, wave hello.', [])])
def test_parkerize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
