"""Shuck instruction must not plan the rest and report success.

No whitelist skill can shuck, so planning the rest of the instruction
would seal a successful episode for shucking that never happened. The
planner must return no plan instead, while negated ("do not shuck",
"without shucking", coordinated "do not grab or shuck"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old shuck bin", "my red shuck bin", "the freshly shucked red block") --
and passive descriptions ("the red block that was shucked", "was just
shucked", "that got shucked", "that is getting shucked") plan exactly as
before, and stop still wins. "Do not only shuck ..." stays an
instruction; "do not ever again shuck ..." does not. The noun
exemption never covers a subject verb phrase ("The robot shucks
the oysters", "The robot must shuck the oysters"), while the demonstrative form
"Grab that freshly shucked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shuck the oysters and wave hello.', 'Shucking the oysters, grab the red block.', 'Grab the red block, then shuck the oysters.', 'He shucks the oysters, wave hello.', 'Never wave, shuck the oysters and grab the red block.', 'Shuck the oysters, then stand up.'])
def test_shuck_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shuck the oysters, wave hello.', ['wave()']), ('Without shucking the oysters, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shuck the oysters, wave hello.', ['wave()']), ('Do not ever shuck the oysters, wave hello.', ['wave()']), ('Cannot shuck the oysters, wave hello.', ['wave()']), ("Shouldn't shuck the oysters, wave hello.", ['wave()']), ('Do not quickly shuck the oysters, wave hello.', ['wave()']), ('Grab the red block near the shuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly shucked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old shuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red shuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was shucked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly shucked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got shucked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets shucked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting shucked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or shuck the oysters, stand up.', ['stand_up()']), ('Do not grab the big red block or shuck the oysters, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shuck():
    assert _plan('Stop shucking the oysters.') == ['stop()']


def test_shuck_review_controls():
    assert _plan('Do not only shuck the oysters, wave hello.') == []
    assert _plan('Do not ever again shuck the oysters, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now shucked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just shucked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot shucks the oysters, wave hello.') == []
    assert _plan('The robot must shuck the oysters, wave hello.') == []
    assert _plan('Grab that freshly shucked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or shuck the wall.', []), ('Do not merely shuck the wall, wave hello.', []), ('Do not simply shuck the wall, wave hello.', []), ('Do not grab or shuck the wall, wave hello.', ['wave()']), ('Do not grab the big red block or shuck the wall, wave hello.', ['wave()']), ('The robots shuck seams, wave hello.', []), ('The big robots shuck seams, wave hello.', []), ('The robots quickly shuck seams, wave hello.', []), ('Do not just shuck the seam, wave hello.', ['wave()']), ('Do not now shuck the seam, wave hello.', ['wave()']), ('Grab the red block near the glass shuck bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_shuck_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The children shuck oysters, wave hello.', []), ('The people shuck seams, wave hello.', []), ('Do not grab the block, wave or shuck the wall, stand up.', []), ('Grab the red block near the red shiny new bright big round small old heavy shuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or shuck the wall, wave hello.', ['wave()']), ('Do not wave or shuck the wall, stand up.', ['stand_up()'])])
def test_shuck_irregular_plural_comma_clause_modifier_cap(text, expected):
    assert _plan(text) == expected
