"""Mercerize instruction must not plan the rest and report success.

No whitelist skill can mercerize, so planning the rest of the instruction
would seal a successful episode for mercerizing that never happened. The
planner must return no plan instead, while negated ("do not mercerize",
"without mercerizing", coordinated "do not grab or mercerize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old mercerize bin", "my red mercerize bin", "the freshly mercerized red block") --
and passive descriptions ("the red block that was mercerized", "was just
mercerized", "that got mercerized", "that is getting mercerized") plan exactly as
before, and stop still wins. "Do not only mercerize ..." stays an
instruction; "do not ever again mercerize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot mercerizes
the cloth", "The robot must mercerize the cloth"), while the demonstrative form
"Grab that freshly mercerized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mercerize the cloth and wave hello.', 'Mercerizing the cloth, grab the red block.', 'Grab the red block, then mercerize the cloth.', 'He mercerizes the cloth, wave hello.', 'Never wave, mercerize the cloth and grab the red block.', 'Mercerize the cloth, then stand up.'])
def test_mercerize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mercerize the cloth, wave hello.', ['wave()']), ('Without mercerizing the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mercerize the cloth, wave hello.', ['wave()']), ('Do not ever mercerize the cloth, wave hello.', ['wave()']), ('Cannot mercerize the cloth, wave hello.', ['wave()']), ("Shouldn't mercerize the cloth, wave hello.", ['wave()']), ('Do not quickly mercerize the cloth, wave hello.', ['wave()']), ('Grab the red block near the mercerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red mercerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly mercerized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old mercerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red mercerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was mercerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly mercerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got mercerized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets mercerized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting mercerized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or mercerize the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or mercerize the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mercerize():
    assert _plan('Stop mercerizing the cloth.') == ['stop()']


def test_mercerize_review_controls():
    assert _plan('Do not only mercerize the cloth, wave hello.') == []
    assert _plan('Do not ever again mercerize the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now mercerized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just mercerized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot mercerizes the cloth, wave hello.') == []
    assert _plan('The robot must mercerize the cloth, wave hello.') == []
    assert _plan('Grab that freshly mercerized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or mercerize the wall.', []), ('Do not merely mercerize the wall, wave hello.', []), ('Do not simply mercerize the wall, wave hello.', []), ('Do not grab or mercerize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or mercerize the wall, wave hello.', ['wave()']), ('The robots mercerize seams, wave hello.', []), ('The big robots mercerize seams, wave hello.', []), ('The robots quickly mercerize seams, wave hello.', []), ('Do not just mercerize the seam, wave hello.', ['wave()']), ('Do not now mercerize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass mercerize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children mercerize hides, wave hello.', []), ('The robots do mercerize hides, wave hello.', []), ('Do not grab the block, wave or mercerize the wall, stand up.', [])])
def test_mercerize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
