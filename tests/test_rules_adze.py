"""Adze instruction must not plan the rest and report success.

No whitelist skill can adze, so planning the rest of the instruction
would seal a successful episode for adzing that never happened. The
planner must return no plan instead, while negated ("do not adze",
"without adzing", coordinated "do not grab or adze"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old adze bin", "my red adze bin", "the freshly adzed red block") --
and passive descriptions ("the red block that was adzed", "was just
adzed", "that got adzed", "that is getting adzed") plan exactly as
before, and stop still wins. "Do not only adze ..." stays an
instruction; "do not ever again adze ..." does not. The noun
exemption never covers a subject verb phrase ("The robot adzes
the beam", "The robot must adze the beam"), while the demonstrative form
"Grab that freshly adzed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Adze the beam and wave hello.', 'Adzing the beam, grab the red block.', 'Grab the red block, then adze the beam.', 'He adzes the beam, wave hello.', 'Never wave, adze the beam and grab the red block.', 'Adze the beam, then stand up.'])
def test_adze_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not adze the beam, wave hello.', ['wave()']), ('Without adzing the beam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never adze the beam, wave hello.', ['wave()']), ('Do not ever adze the beam, wave hello.', ['wave()']), ('Cannot adze the beam, wave hello.', ['wave()']), ("Shouldn't adze the beam, wave hello.", ['wave()']), ('Do not quickly adze the beam, wave hello.', ['wave()']), ('Grab the red block near the adze bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red adze bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly adzed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old adze bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red adze bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was adzed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly adzed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got adzed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets adzed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting adzed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or adze the beam, stand up.', ['stand_up()']), ('Do not grab the big red block or adze the beam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_adze():
    assert _plan('Stop adzing the beam.') == ['stop()']


def test_adze_review_controls():
    assert _plan('Do not only adze the beam, wave hello.') == []
    assert _plan('Do not ever again adze the beam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now adzed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just adzed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot adzes the beam, wave hello.') == []
    assert _plan('The robot must adze the beam, wave hello.') == []
    assert _plan('Grab that freshly adzed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or adze the wall.', []), ('Do not merely adze the wall, wave hello.', []), ('Do not simply adze the wall, wave hello.', []), ('Do not grab or adze the wall, wave hello.', ['wave()']), ('Do not grab the big red block or adze the wall, wave hello.', ['wave()']), ('The robots adze seams, wave hello.', []), ('The big robots adze seams, wave hello.', []), ('The robots quickly adze seams, wave hello.', []), ('Do not just adze the seam, wave hello.', ['wave()']), ('Do not now adze the seam, wave hello.', ['wave()']), ('Grab the red block near the glass adze bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_adze_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
