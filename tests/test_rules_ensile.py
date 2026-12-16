"""Ensile instruction must not plan the rest and report success.

No whitelist skill can ensile, so planning the rest of the instruction
would seal a successful episode for ensiling that never happened. The
planner must return no plan instead, while negated ("do not ensile",
"without ensiling", coordinated "do not grab or ensile"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old ensile bin", "my red ensile bin", "the freshly ensiled red block") --
and passive descriptions ("the red block that was ensiled", "was just
ensiled", "that got ensiled", "that is getting ensiled") plan exactly as
before, and stop still wins. "Do not only ensile ..." stays an
instruction; "do not ever again ensile ..." does not. The noun
exemption never covers a subject verb phrase ("The robot ensiles
the fodder", "The robot must ensile the fodder"), while the demonstrative form
"Grab that freshly ensiled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ensile the fodder and wave hello.', 'Ensiling the fodder, grab the red block.', 'Grab the red block, then ensile the fodder.', 'He ensiles the fodder, wave hello.', 'Never wave, ensile the fodder and grab the red block.', 'Ensile the fodder, then stand up.'])
def test_ensile_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ensile the fodder, wave hello.', ['wave()']), ('Without ensiling the fodder, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ensile the fodder, wave hello.', ['wave()']), ('Do not ever ensile the fodder, wave hello.', ['wave()']), ('Cannot ensile the fodder, wave hello.', ['wave()']), ("Shouldn't ensile the fodder, wave hello.", ['wave()']), ('Do not quickly ensile the fodder, wave hello.', ['wave()']), ('Grab the red block near the ensile bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ensile bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly ensiled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old ensile bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red ensile bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was ensiled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly ensiled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got ensiled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets ensiled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting ensiled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or ensile the fodder, stand up.', ['stand_up()']), ('Do not grab the big red block or ensile the fodder, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ensile():
    assert _plan('Stop ensiling the fodder.') == ['stop()']


def test_ensile_review_controls():
    assert _plan('Do not only ensile the fodder, wave hello.') == []
    assert _plan('Do not ever again ensile the fodder, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now ensiled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just ensiled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot ensiles the fodder, wave hello.') == []
    assert _plan('The robot must ensile the fodder, wave hello.') == []
    assert _plan('Grab that freshly ensiled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ensile the wall.', []), ('Do not merely ensile the wall, wave hello.', []), ('Do not simply ensile the wall, wave hello.', []), ('Do not grab or ensile the wall, wave hello.', ['wave()']), ('Do not grab the big red block or ensile the wall, wave hello.', ['wave()']), ('The robots ensile seams, wave hello.', []), ('The big robots ensile seams, wave hello.', []), ('The robots quickly ensile seams, wave hello.', []), ('Do not just ensile the seam, wave hello.', ['wave()']), ('Do not now ensile the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ensile bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_ensile_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
