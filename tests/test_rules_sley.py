"""Sley instruction must not plan the rest and report success.

No whitelist skill can sley, so planning the rest of the instruction
would seal a successful episode for sleying that never happened. The
planner must return no plan instead, while negated ("do not sley",
"without sleying", coordinated "do not grab or sley"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sley bin", "my red sley bin", "the freshly sleyed red block") --
and passive descriptions ("the red block that was sleyed", "was just
sleyed", "that got sleyed", "that is getting sleyed") plan exactly as
before, and stop still wins. "Do not only sley ..." stays an
instruction; "do not ever again sley ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sleys
the reed", "The robot must sley the reed"), while the demonstrative form
"Grab that freshly sleyed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sley the reed and wave hello.', 'Sleying the reed, grab the red block.', 'Grab the red block, then sley the reed.', 'He sleys the reed, wave hello.', 'Never wave, sley the reed and grab the red block.', 'Sley the reed, then stand up.'])
def test_sley_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sley the reed, wave hello.', ['wave()']), ('Without sleying the reed, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sley the reed, wave hello.', ['wave()']), ('Do not ever sley the reed, wave hello.', ['wave()']), ('Cannot sley the reed, wave hello.', ['wave()']), ("Shouldn't sley the reed, wave hello.", ['wave()']), ('Do not quickly sley the reed, wave hello.', ['wave()']), ('Grab the red block near the sley bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sley bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sleyed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sley bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sley bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sleyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sleyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sleyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sleyed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sleyed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sley the reed, stand up.', ['stand_up()']), ('Do not grab the big red block or sley the reed, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sley():
    assert _plan('Stop sleying the reed.') == ['stop()']


def test_sley_review_controls():
    assert _plan('Do not only sley the reed, wave hello.') == []
    assert _plan('Do not ever again sley the reed, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sleyed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sleyed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sleys the reed, wave hello.') == []
    assert _plan('The robot must sley the reed, wave hello.') == []
    assert _plan('Grab that freshly sleyed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sley the wall.', []), ('Do not merely sley the wall, wave hello.', []), ('Do not simply sley the wall, wave hello.', []), ('Do not solely sley the wall, wave hello.', []), ('Do not grab or sley the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sley the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sley the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from sleying the wall, wave hello.', ['wave()']), ('Avoid sleying the wall, wave hello.', ['wave()']), ('Skip sleying the wall, wave hello.', ['wave()']), ('The robots in the lab sley seams, wave hello.', []), ('The robots that work sley seams, wave hello.', []), ('The police sley trays, wave hello.', []), ('The alumni sley trays, wave hello.', []), ('Do not grab the big red block near the blue box or sley the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sleyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently sleyed.', ['walk_toward(target=red_block)', 'grab()']), ('Sleying is slow, wave hello.', ['wave()']), ('Sley bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the sleys.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining sleyed, wave hello.', []), ('Do a sley wave.', []), ('Do not grab and sley the wall, wave hello.', ['wave()']), ('Do not under any circumstances sley the wall, wave hello.', ['wave()']), ('Sl ey the wall and wave hello.', []), ('Do not sl ey the wall, wave hello.', ['wave()']), ('The robots sley seams, wave hello.', []), ('The big robots sley seams, wave hello.', []), ('The robots quickly sley seams, wave hello.', []), ('Do not just sley the seam, wave hello.', ['wave()']), ('Do not now sley the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sley bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sley hides, wave hello.', []), ('The robots do sley hides, wave hello.', []), ('Do not grab the block, wave or sley the wall, stand up.', []), ('The robots often sley seams, wave hello.', []), ('The robots together sley seams, wave hello.', [])])
def test_sley_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
