"""Scumble instruction must not plan the rest and report success.

No whitelist skill can scumble, so planning the rest of the instruction
would seal a successful episode for scumbling that never happened. The
planner must return no plan instead, while negated ("do not scumble",
"without scumbling", coordinated "do not grab or scumble"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old scumble bin", "my red scumble bin", "the freshly scumbled red block") --
and passive descriptions ("the red block that was scumbled", "was just
scumbled", "that got scumbled", "that is getting scumbled") plan exactly as
before, and stop still wins. "Do not only scumble ..." stays an
instruction; "do not ever again scumble ..." does not. The noun
exemption never covers a subject verb phrase ("The robot scumbles
the painting", "The robot must scumble the painting"), while the demonstrative form
"Grab that freshly scumbled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scumble the painting and wave hello.', 'Scumbling the painting, grab the red block.', 'Grab the red block, then scumble the painting.', 'He scumbles the painting, wave hello.', 'Never wave, scumble the painting and grab the red block.', 'Scumble the painting, then stand up.'])
def test_scumble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scumble the painting, wave hello.', ['wave()']), ('Without scumbling the painting, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scumble the painting, wave hello.', ['wave()']), ('Do not ever scumble the painting, wave hello.', ['wave()']), ('Cannot scumble the painting, wave hello.', ['wave()']), ("Shouldn't scumble the painting, wave hello.", ['wave()']), ('Do not quickly scumble the painting, wave hello.', ['wave()']), ('Grab the red block near the scumble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red scumble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly scumbled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old scumble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red scumble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was scumbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly scumbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got scumbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets scumbled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting scumbled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or scumble the painting, stand up.', ['stand_up()']), ('Do not grab the big red block or scumble the painting, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scumble():
    assert _plan('Stop scumbling the painting.') == ['stop()']


def test_scumble_review_controls():
    assert _plan('Do not only scumble the painting, wave hello.') == []
    assert _plan('Do not ever again scumble the painting, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now scumbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just scumbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot scumbles the painting, wave hello.') == []
    assert _plan('The robot must scumble the painting, wave hello.') == []
    assert _plan('Grab that freshly scumbled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Grab the painting that scumbles, wave hello.', ['grab()']), ('Grab the painting which scumbles, wave hello.', ['grab()']), ('The robot scumbles the painting, wave hello.', [])])
def test_scumble_relative_clause_description(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or scumble the wall.', []), ('Do not merely scumble the wall, wave hello.', []), ('Do not simply scumble the wall, wave hello.', []), ('Do not grab or scumble the wall, wave hello.', ['wave()']), ('Do not grab the big red block or scumble the wall, wave hello.', ['wave()']), ('The robots scumble seams, wave hello.', []), ('The big robots scumble seams, wave hello.', []), ('The robots quickly scumble seams, wave hello.', []), ('Do not just scumble the seam, wave hello.', ['wave()']), ('Do not now scumble the seam, wave hello.', ['wave()']), ('Grab the red block near the glass scumble bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_scumble_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
