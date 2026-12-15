"""Spheroidize instruction must not plan the rest and report success.

No whitelist skill can spheroidize, so planning the rest of the instruction
would seal a successful episode for spheroidizing that never happened. The
planner must return no plan instead, while negated ("do not spheroidize",
"without spheroidizing", coordinated "do not grab or spheroidize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old spheroidize bin", "my red spheroidize bin", "the freshly spheroidized red block") --
and passive descriptions ("the red block that was spheroidized", "was just
spheroidized", "that got spheroidized", "that is getting spheroidized") plan exactly as
before, and stop still wins. "Do not only spheroidize ..." stays an
instruction; "do not ever again spheroidize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot spheroidizes
the steel", "The robot must spheroidize the steel"), while the demonstrative form
"Grab that freshly spheroidized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Spheroidize the steel and wave hello.', 'Spheroidizing the steel, grab the red block.', 'Grab the red block, then spheroidize the steel.', 'He spheroidizes the steel, wave hello.', 'Never wave, spheroidize the steel and grab the red block.', 'Spheroidize the steel, then stand up.'])
def test_spheroidize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not spheroidize the steel, wave hello.', ['wave()']), ('Without spheroidizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never spheroidize the steel, wave hello.', ['wave()']), ('Do not ever spheroidize the steel, wave hello.', ['wave()']), ('Cannot spheroidize the steel, wave hello.', ['wave()']), ("Shouldn't spheroidize the steel, wave hello.", ['wave()']), ('Do not quickly spheroidize the steel, wave hello.', ['wave()']), ('Grab the red block near the spheroidize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red spheroidize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly spheroidized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old spheroidize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red spheroidize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was spheroidized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly spheroidized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got spheroidized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets spheroidized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting spheroidized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or spheroidize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or spheroidize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_spheroidize():
    assert _plan('Stop spheroidizing the steel.') == ['stop()']


def test_spheroidize_review_controls():
    assert _plan('Do not only spheroidize the steel, wave hello.') == []
    assert _plan('Do not ever again spheroidize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now spheroidized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just spheroidized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot spheroidizes the steel, wave hello.') == []
    assert _plan('The robot must spheroidize the steel, wave hello.') == []
    assert _plan('Grab that freshly spheroidized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or spheroidize the wall.', []), ('Do not merely spheroidize the wall, wave hello.', []), ('Do not simply spheroidize the wall, wave hello.', []), ('Do not solely spheroidize the wall, wave hello.', []), ('Do not grab or spheroidize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or spheroidize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor spheroidize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from spheroidizing the wall, wave hello.', ['wave()']), ('Avoid spheroidizing the wall, wave hello.', ['wave()']), ('Skip spheroidizing the wall, wave hello.', ['wave()']), ('The robots spheroidize seams, wave hello.', []), ('The big robots spheroidize seams, wave hello.', []), ('The robots quickly spheroidize seams, wave hello.', []), ('Do not just spheroidize the seam, wave hello.', ['wave()']), ('Do not now spheroidize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass spheroidize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children spheroidize hides, wave hello.', []), ('The robots do spheroidize hides, wave hello.', []), ('Do not grab the block, wave or spheroidize the wall, stand up.', [])])
def test_spheroidize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or spheroidize the wall.', []), ('Do not merely spheroidize the wall, wave hello.', []), ('Do not simply spheroidize the wall, wave hello.', []), ('Do not solely spheroidize the wall, wave hello.', []), ('Do not grab or spheroidize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or spheroidize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor spheroidize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from spheroidizing the wall, wave hello.', ['wave()']), ('Avoid spheroidizing the wall, wave hello.', ['wave()']), ('Skip spheroidizing the wall, wave hello.', ['wave()']), ('The robots in the lab spheroidize seams, wave hello.', []), ('The robots that work spheroidize seams, wave hello.', []), ('The police spheroidize trays, wave hello.', []), ('The alumni spheroidize trays, wave hello.', []), ('Do not grab the big red block near the blue box or spheroidize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly spheroidized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently spheroidized.', ['walk_toward(target=red_block)', 'grab()']), ('Spheroidizing is slow, wave hello.', ['wave()']), ('Spheroidize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots spheroidize seams, wave hello.', []), ('The big robots spheroidize seams, wave hello.', []), ('The robots quickly spheroidize seams, wave hello.', []), ('Do not just spheroidize the seam, wave hello.', ['wave()']), ('Do not now spheroidize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass spheroidize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children spheroidize hides, wave hello.', []), ('The robots do spheroidize hides, wave hello.', []), ('Do not grab the block, wave or spheroidize the wall, stand up.', []), ('The robots often spheroidize seams, wave hello.', []), ('The robots together spheroidize seams, wave hello.', [])])
def test_spheroidize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
