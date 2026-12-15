"""Boronize instruction must not plan the rest and report success.

No whitelist skill can boronize, so planning the rest of the instruction
would seal a successful episode for boronizing that never happened. The
planner must return no plan instead, while negated ("do not boronize",
"without boronizing", coordinated "do not grab or boronize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old boronize bin", "my red boronize bin", "the freshly boronized red block") --
and passive descriptions ("the red block that was boronized", "was just
boronized", "that got boronized", "that is getting boronized") plan exactly as
before, and stop still wins. "Do not only boronize ..." stays an
instruction; "do not ever again boronize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot boronizes
the steel", "The robot must boronize the steel"), while the demonstrative form
"Grab that freshly boronized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Boronize the steel and wave hello.', 'Boronizing the steel, grab the red block.', 'Grab the red block, then boronize the steel.', 'He boronizes the steel, wave hello.', 'Never wave, boronize the steel and grab the red block.', 'Boronize the steel, then stand up.'])
def test_boronize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not boronize the steel, wave hello.', ['wave()']), ('Without boronizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never boronize the steel, wave hello.', ['wave()']), ('Do not ever boronize the steel, wave hello.', ['wave()']), ('Cannot boronize the steel, wave hello.', ['wave()']), ("Shouldn't boronize the steel, wave hello.", ['wave()']), ('Do not quickly boronize the steel, wave hello.', ['wave()']), ('Grab the red block near the boronize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red boronize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly boronized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old boronize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red boronize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was boronized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly boronized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got boronized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets boronized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting boronized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or boronize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or boronize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_boronize():
    assert _plan('Stop boronizing the steel.') == ['stop()']


def test_boronize_review_controls():
    assert _plan('Do not only boronize the steel, wave hello.') == []
    assert _plan('Do not ever again boronize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now boronized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just boronized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot boronizes the steel, wave hello.') == []
    assert _plan('The robot must boronize the steel, wave hello.') == []
    assert _plan('Grab that freshly boronized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or boronize the wall.', []), ('Do not merely boronize the wall, wave hello.', []), ('Do not simply boronize the wall, wave hello.', []), ('Do not solely boronize the wall, wave hello.', []), ('Do not grab or boronize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or boronize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor boronize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from boronizing the wall, wave hello.', ['wave()']), ('Avoid boronizing the wall, wave hello.', ['wave()']), ('Skip boronizing the wall, wave hello.', ['wave()']), ('The robots in the lab boronize seams, wave hello.', []), ('The robots that work boronize seams, wave hello.', []), ('The police boronize trays, wave hello.', []), ('The alumni boronize trays, wave hello.', []), ('Do not grab the big red block near the blue box or boronize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly boronized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently boronized.', ['walk_toward(target=red_block)', 'grab()']), ('Boronizing is slow, wave hello.', ['wave()']), ('Boronize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the boronizes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining boronized, wave hello.', []), ('Do a boronize wave.', []), ('Do not grab and boronize the wall, wave hello.', ['wave()']), ('Do not under any circumstances boronize the wall, wave hello.', ['wave()']), ('Bo ronize the wall and wave hello.', []), ('Do not bo ronize the wall, wave hello.', ['wave()']), ('Grab the red block and use the boronize on it.', []), ('Grab the red block and apply the boronize to it.', []), ('Wave hello and pour the boronize on the block.', []), ('Grab the red block near the boronize on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots boronize seams, wave hello.', []), ('The big robots boronize seams, wave hello.', []), ('The robots quickly boronize seams, wave hello.', []), ('Do not just boronize the seam, wave hello.', ['wave()']), ('Do not now boronize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass boronize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children boronize hides, wave hello.', []), ('The robots do boronize hides, wave hello.', []), ('Do not grab the block, wave or boronize the wall, stand up.', []), ('The robots often boronize seams, wave hello.', []), ('The robots together boronize seams, wave hello.', [])])
def test_boronize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
