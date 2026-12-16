"""Skim instruction must not plan the rest and report success.

No whitelist skill can skim, so planning the rest of the instruction
would seal a successful episode for skimming that never happened. The
planner must return no plan instead, while negated ("do not skim",
"without skimming", coordinated "do not grab or skim"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old skim bin", "my red skim bin", "the freshly skimmed red block") --
and passive descriptions ("the red block that was skimmed", "was just
skimmed", "that got skimmed", "that is getting skimmed") plan exactly as
before, and stop still wins. "Do not only skim ..." stays an
instruction; "do not ever again skim ..." does not. The noun
exemption never covers a subject verb phrase ("The robot skims
the milk", "The robot must skim the milk"), while the demonstrative form
"Grab that freshly skimmed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Skim the milk and wave hello.', 'Skimming the milk, grab the red block.', 'Grab the red block, then skim the milk.', 'He skims the milk, wave hello.', 'Never wave, skim the milk and grab the red block.', 'Skim the milk, then stand up.'])
def test_skim_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not skim the milk, wave hello.', ['wave()']), ('Without skimming the milk, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never skim the milk, wave hello.', ['wave()']), ('Do not ever skim the milk, wave hello.', ['wave()']), ('Cannot skim the milk, wave hello.', ['wave()']), ("Shouldn't skim the milk, wave hello.", ['wave()']), ('Do not quickly skim the milk, wave hello.', ['wave()']), ('Grab the red block near the skim bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red skim bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly skimmed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old skim bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red skim bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was skimmed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly skimmed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got skimmed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets skimmed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting skimmed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or skim the milk, stand up.', ['stand_up()']), ('Do not grab the big red block or skim the milk, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_skim():
    assert _plan('Stop skimming the milk.') == ['stop()']


def test_skim_review_controls():
    assert _plan('Do not only skim the milk, wave hello.') == []
    assert _plan('Do not ever again skim the milk, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now skimmed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just skimmed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot skims the milk, wave hello.') == []
    assert _plan('The robot must skim the milk, wave hello.') == []
    assert _plan('Grab that freshly skimmed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or skim the wall.', []), ('Do not merely skim the wall, wave hello.', []), ('Do not simply skim the wall, wave hello.', []), ('Do not grab or skim the wall, wave hello.', ['wave()']), ('Do not grab the big red block or skim the wall, wave hello.', ['wave()']), ('The robots skim seams, wave hello.', []), ('The big robots skim seams, wave hello.', []), ('The robots quickly skim seams, wave hello.', []), ('Do not just skim the seam, wave hello.', ['wave()']), ('Do not now skim the seam, wave hello.', ['wave()']), ('Grab the red block near the glass skim bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_skim_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
