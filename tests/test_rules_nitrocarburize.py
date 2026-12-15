"""Nitrocarburize instruction must not plan the rest and report success.

No whitelist skill can nitrocarburize, so planning the rest of the instruction
would seal a successful episode for nitrocarburizing that never happened. The
planner must return no plan instead, while negated ("do not nitrocarburize",
"without nitrocarburizing", coordinated "do not grab or nitrocarburize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old nitrocarburize bin", "my red nitrocarburize bin", "the freshly nitrocarburized red block") --
and passive descriptions ("the red block that was nitrocarburized", "was just
nitrocarburized", "that got nitrocarburized", "that is getting nitrocarburized") plan exactly as
before, and stop still wins. "Do not only nitrocarburize ..." stays an
instruction; "do not ever again nitrocarburize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot nitrocarburizes
the steel", "The robot must nitrocarburize the steel"), while the demonstrative form
"Grab that freshly nitrocarburized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Nitrocarburize the steel and wave hello.', 'Nitrocarburizing the steel, grab the red block.', 'Grab the red block, then nitrocarburize the steel.', 'He nitrocarburizes the steel, wave hello.', 'Never wave, nitrocarburize the steel and grab the red block.', 'Nitrocarburize the steel, then stand up.'])
def test_nitrocarburize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not nitrocarburize the steel, wave hello.', ['wave()']), ('Without nitrocarburizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never nitrocarburize the steel, wave hello.', ['wave()']), ('Do not ever nitrocarburize the steel, wave hello.', ['wave()']), ('Cannot nitrocarburize the steel, wave hello.', ['wave()']), ("Shouldn't nitrocarburize the steel, wave hello.", ['wave()']), ('Do not quickly nitrocarburize the steel, wave hello.', ['wave()']), ('Grab the red block near the nitrocarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red nitrocarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly nitrocarburized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old nitrocarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red nitrocarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was nitrocarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly nitrocarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got nitrocarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets nitrocarburized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting nitrocarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or nitrocarburize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or nitrocarburize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_nitrocarburize():
    assert _plan('Stop nitrocarburizing the steel.') == ['stop()']


def test_nitrocarburize_review_controls():
    assert _plan('Do not only nitrocarburize the steel, wave hello.') == []
    assert _plan('Do not ever again nitrocarburize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now nitrocarburized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just nitrocarburized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot nitrocarburizes the steel, wave hello.') == []
    assert _plan('The robot must nitrocarburize the steel, wave hello.') == []
    assert _plan('Grab that freshly nitrocarburized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or nitrocarburize the wall.', []), ('Do not merely nitrocarburize the wall, wave hello.', []), ('Do not simply nitrocarburize the wall, wave hello.', []), ('Do not solely nitrocarburize the wall, wave hello.', []), ('Do not grab or nitrocarburize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or nitrocarburize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor nitrocarburize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from nitrocarburizing the wall, wave hello.', ['wave()']), ('Avoid nitrocarburizing the wall, wave hello.', ['wave()']), ('Skip nitrocarburizing the wall, wave hello.', ['wave()']), ('The robots in the lab nitrocarburize seams, wave hello.', []), ('The robots that work nitrocarburize seams, wave hello.', []), ('The police nitrocarburize trays, wave hello.', []), ('The alumni nitrocarburize trays, wave hello.', []), ('Do not grab the big red block near the blue box or nitrocarburize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly nitrocarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently nitrocarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Nitrocarburizing is slow, wave hello.', ['wave()']), ('Nitrocarburize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots nitrocarburize seams, wave hello.', []), ('The big robots nitrocarburize seams, wave hello.', []), ('The robots quickly nitrocarburize seams, wave hello.', []), ('Do not just nitrocarburize the seam, wave hello.', ['wave()']), ('Do not now nitrocarburize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass nitrocarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children nitrocarburize hides, wave hello.', []), ('The robots do nitrocarburize hides, wave hello.', []), ('Do not grab the block, wave or nitrocarburize the wall, stand up.', []), ('The robots often nitrocarburize seams, wave hello.', []), ('The robots together nitrocarburize seams, wave hello.', [])])
def test_nitrocarburize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
