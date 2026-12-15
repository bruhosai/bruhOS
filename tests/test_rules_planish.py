"""Planish instruction must not plan the rest and report success.

No whitelist skill can planish, so planning the rest of the instruction
would seal a successful episode for planishing that never happened. The
planner must return no plan instead, while negated ("do not planish",
"without planishing", coordinated "do not grab or planish"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old planish bin", "my red planish bin", "the freshly planished red block") --
and passive descriptions ("the red block that was planished", "was just
planished", "that got planished", "that is getting planished") plan exactly as
before, and stop still wins. "Do not only planish ..." stays an
instruction; "do not ever again planish ..." does not. The noun
exemption never covers a subject verb phrase ("The robot planishes
the metal", "The robot must planish the metal"), while the demonstrative form
"Grab that freshly planished red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Planish the metal and wave hello.', 'Planishing the metal, grab the red block.', 'Grab the red block, then planish the metal.', 'He planishes the metal, wave hello.', 'Never wave, planish the metal and grab the red block.', 'Planish the metal, then stand up.'])
def test_planish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not planish the metal, wave hello.', ['wave()']), ('Without planishing the metal, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never planish the metal, wave hello.', ['wave()']), ('Do not ever planish the metal, wave hello.', ['wave()']), ('Cannot planish the metal, wave hello.', ['wave()']), ("Shouldn't planish the metal, wave hello.", ['wave()']), ('Do not quickly planish the metal, wave hello.', ['wave()']), ('Grab the red block near the planish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red planish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly planished red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old planish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red planish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was planished.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly planished.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got planished.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets planished every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting planished.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or planish the metal, stand up.', ['stand_up()']), ('Do not grab the big red block or planish the metal, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_planish():
    assert _plan('Stop planishing the metal.') == ['stop()']


def test_planish_review_controls():
    assert _plan('Do not only planish the metal, wave hello.') == []
    assert _plan('Do not ever again planish the metal, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now planished.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just planished.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot planishes the metal, wave hello.') == []
    assert _plan('The robot must planish the metal, wave hello.') == []
    assert _plan('Grab that freshly planished red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or planish the wall.', []), ('Do not merely planish the wall, wave hello.', []), ('Do not simply planish the wall, wave hello.', []), ('Do not grab or planish the wall, wave hello.', ['wave()']), ('Do not grab the big red block or planish the wall, wave hello.', ['wave()']), ('The robots planish seams, wave hello.', []), ('The big robots planish seams, wave hello.', []), ('The robots quickly planish seams, wave hello.', []), ('Do not just planish the seam, wave hello.', ['wave()']), ('Do not now planish the seam, wave hello.', ['wave()']), ('Grab the red block near the glass planish bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_planish_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
