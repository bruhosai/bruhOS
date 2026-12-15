"""Devein instruction must not plan the rest and report success.

No whitelist skill can devein, so planning the rest of the instruction
would seal a successful episode for deveining that never happened. The
planner must return no plan instead, while negated ("do not devein",
"without deveining", coordinated "do not grab or devein"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old devein bin", "my red devein bin", "the freshly deveined red block") --
and passive descriptions ("the red block that was deveined", "was just
deveined", "that got deveined", "that is getting deveined") plan exactly as
before, and stop still wins. "Do not only devein ..." stays an
instruction; "do not ever again devein ..." does not. The noun
exemption never covers a subject verb phrase ("The robot deveins
the shrimp", "The robot must devein the shrimp"), while the demonstrative form
"Grab that freshly deveined red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Devein the shrimp and wave hello.', 'Deveining the shrimp, grab the red block.', 'Grab the red block, then devein the shrimp.', 'He deveins the shrimp, wave hello.', 'Never wave, devein the shrimp and grab the red block.', 'Devein the shrimp, then stand up.'])
def test_devein_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not devein the shrimp, wave hello.', ['wave()']), ('Without deveining the shrimp, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never devein the shrimp, wave hello.', ['wave()']), ('Do not ever devein the shrimp, wave hello.', ['wave()']), ('Cannot devein the shrimp, wave hello.', ['wave()']), ("Shouldn't devein the shrimp, wave hello.", ['wave()']), ('Do not quickly devein the shrimp, wave hello.', ['wave()']), ('Grab the red block near the devein bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red devein bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly deveined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old devein bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red devein bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was deveined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly deveined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got deveined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets deveined every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting deveined.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or devein the shrimp, stand up.', ['stand_up()']), ('Do not grab the big red block or devein the shrimp, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_devein():
    assert _plan('Stop deveining the shrimp.') == ['stop()']


def test_devein_review_controls():
    assert _plan('Do not only devein the shrimp, wave hello.') == []
    assert _plan('Do not ever again devein the shrimp, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now deveined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just deveined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot deveins the shrimp, wave hello.') == []
    assert _plan('The robot must devein the shrimp, wave hello.') == []
    assert _plan('Grab that freshly deveined red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or devein the wall.', []), ('Do not merely devein the wall, wave hello.', []), ('Do not simply devein the wall, wave hello.', []), ('Do not grab or devein the wall, wave hello.', ['wave()']), ('Do not grab the big red block or devein the wall, wave hello.', ['wave()']), ('The robots devein seams, wave hello.', []), ('The big robots devein seams, wave hello.', []), ('The robots quickly devein seams, wave hello.', []), ('Do not just devein the seam, wave hello.', ['wave()']), ('Do not now devein the seam, wave hello.', ['wave()']), ('Grab the red block near the glass devein bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_devein_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
