"""Bonderize instruction must not plan the rest and report success.

No whitelist skill can bonderize, so planning the rest of the instruction
would seal a successful episode for bonderizing that never happened. The
planner must return no plan instead, while negated ("do not bonderize",
"without bonderizing", coordinated "do not grab or bonderize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bonderize bin", "my red bonderize bin", "the freshly bonderized red block") --
and passive descriptions ("the red block that was bonderized", "was just
bonderized", "that got bonderized", "that is getting bonderized") plan exactly as
before, and stop still wins. "Do not only bonderize ..." stays an
instruction; "do not ever again bonderize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bonderizes
the steel", "The robot must bonderize the steel"), while the demonstrative form
"Grab that freshly bonderized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bonderize the steel and wave hello.', 'Bonderizing the steel, grab the red block.', 'Grab the red block, then bonderize the steel.', 'He bonderizes the steel, wave hello.', 'Never wave, bonderize the steel and grab the red block.', 'Bonderize the steel, then stand up.'])
def test_bonderize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bonderize the steel, wave hello.', ['wave()']), ('Without bonderizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bonderize the steel, wave hello.', ['wave()']), ('Do not ever bonderize the steel, wave hello.', ['wave()']), ('Cannot bonderize the steel, wave hello.', ['wave()']), ("Shouldn't bonderize the steel, wave hello.", ['wave()']), ('Do not quickly bonderize the steel, wave hello.', ['wave()']), ('Grab the red block near the bonderize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bonderize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bonderized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bonderize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bonderize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bonderized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bonderized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bonderized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bonderized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bonderized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bonderize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or bonderize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bonderize():
    assert _plan('Stop bonderizing the steel.') == ['stop()']


def test_bonderize_review_controls():
    assert _plan('Do not only bonderize the steel, wave hello.') == []
    assert _plan('Do not ever again bonderize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bonderized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bonderized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bonderizes the steel, wave hello.') == []
    assert _plan('The robot must bonderize the steel, wave hello.') == []
    assert _plan('Grab that freshly bonderized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bonderize the wall.', []), ('Do not merely bonderize the wall, wave hello.', []), ('Do not simply bonderize the wall, wave hello.', []), ('Do not solely bonderize the wall, wave hello.', []), ('Do not grab or bonderize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bonderize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor bonderize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from bonderizing the wall, wave hello.', ['wave()']), ('Avoid bonderizing the wall, wave hello.', ['wave()']), ('Skip bonderizing the wall, wave hello.', ['wave()']), ('The robots in the lab bonderize seams, wave hello.', []), ('The robots that work bonderize seams, wave hello.', []), ('The police bonderize trays, wave hello.', []), ('The alumni bonderize trays, wave hello.', []), ('Do not grab the big red block near the blue box or bonderize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bonderized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bonderized.', ['walk_toward(target=red_block)', 'grab()']), ('Bonderizing is slow, wave hello.', ['wave()']), ('Bonderize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the bonderizes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining bonderized, wave hello.', []), ('Do a bonderize wave.', []), ('Do not grab and bonderize the wall, wave hello.', ['wave()']), ('Do not under any circumstances bonderize the wall, wave hello.', ['wave()']), ('Bo nderize the wall and wave hello.', []), ('Do not bo nderize the wall, wave hello.', ['wave()']), ('Grab the red block and use the bonderize on it.', []), ('Grab the red block and apply the bonderize to it.', []), ('Wave hello and pour the bonderize on the block.', []), ('Grab the red block near the bonderize on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots bonderize seams, wave hello.', []), ('The big robots bonderize seams, wave hello.', []), ('The robots quickly bonderize seams, wave hello.', []), ('Do not just bonderize the seam, wave hello.', ['wave()']), ('Do not now bonderize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bonderize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bonderize hides, wave hello.', []), ('The robots do bonderize hides, wave hello.', []), ('Do not grab the block, wave or bonderize the wall, stand up.', []), ('The robots often bonderize seams, wave hello.', []), ('The robots together bonderize seams, wave hello.', [])])
def test_bonderize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
