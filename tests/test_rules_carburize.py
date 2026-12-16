"""Carburize instruction must not plan the rest and report success.

No whitelist skill can carburize, so planning the rest of the instruction
would seal a successful episode for carburizing that never happened. The
planner must return no plan instead, while negated ("do not carburize",
"without carburizing", coordinated "do not grab or carburize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old carburize bin", "my red carburize bin", "the freshly carburized red block") --
and passive descriptions ("the red block that was carburized", "was just
carburized", "that got carburized", "that is getting carburized") plan exactly as
before, and stop still wins. "Do not only carburize ..." stays an
instruction; "do not ever again carburize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot carburizes
the steel", "The robot must carburize the steel"), while the demonstrative form
"Grab that freshly carburized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Carburize the steel and wave hello.', 'Carburizing the steel, grab the red block.', 'Grab the red block, then carburize the steel.', 'He carburizes the steel, wave hello.', 'Never wave, carburize the steel and grab the red block.', 'Carburize the steel, then stand up.'])
def test_carburize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not carburize the steel, wave hello.', ['wave()']), ('Without carburizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never carburize the steel, wave hello.', ['wave()']), ('Do not ever carburize the steel, wave hello.', ['wave()']), ('Cannot carburize the steel, wave hello.', ['wave()']), ("Shouldn't carburize the steel, wave hello.", ['wave()']), ('Do not quickly carburize the steel, wave hello.', ['wave()']), ('Grab the red block near the carburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red carburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly carburized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old carburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red carburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was carburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly carburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got carburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets carburized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting carburized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or carburize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or carburize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_carburize():
    assert _plan('Stop carburizing the steel.') == ['stop()']


def test_carburize_review_controls():
    assert _plan('Do not only carburize the steel, wave hello.') == []
    assert _plan('Do not ever again carburize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now carburized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just carburized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot carburizes the steel, wave hello.') == []
    assert _plan('The robot must carburize the steel, wave hello.') == []
    assert _plan('Grab that freshly carburized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots carburize seams, wave hello.', []), ('The big robots carburize seams, wave hello.', []), ('The robots quickly carburize seams, wave hello.', []), ('Do not just carburize the seam, wave hello.', ['wave()']), ('Do not now carburize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass carburize bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_carburize_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or carburize the wall.', []), ('Do not merely carburize the wall, wave hello.', []), ('Do not simply carburize the wall, wave hello.', []), ('Do not grab or carburize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or carburize the wall, wave hello.', ['wave()']), ('The robots carburize seams, wave hello.', []), ('The big robots carburize seams, wave hello.', []), ('The robots quickly carburize seams, wave hello.', []), ('Do not just carburize the seam, wave hello.', ['wave()']), ('Do not now carburize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass carburize bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_carburize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
