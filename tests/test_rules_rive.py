"""Rive instruction must not plan the rest and report success.

No whitelist skill can rive, so planning the rest of the instruction
would seal a successful episode for riving that never happened. The
planner must return no plan instead, while negated ("do not rive",
"without riving", coordinated "do not grab or rive"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old rive bin", "my red rive bin", "the freshly riven red block") --
and passive descriptions ("the red block that was riven", "was just
riven", "that got riven", "that is getting riven") plan exactly as
before, and stop still wins. "Do not only rive ..." stays an
instruction; "do not ever again rive ..." does not. The noun
exemption never covers a subject verb phrase ("The robot rives
the timber", "The robot must rive the timber"), while the demonstrative form
"Grab that freshly riven red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rive the timber and wave hello.', 'Riving the timber, grab the red block.', 'Grab the red block, then rive the timber.', 'He rives the timber, wave hello.', 'Never wave, rive the timber and grab the red block.', 'Rive the timber, then stand up.'])
def test_rive_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rive the timber, wave hello.', ['wave()']), ('Without riving the timber, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rive the timber, wave hello.', ['wave()']), ('Do not ever rive the timber, wave hello.', ['wave()']), ('Cannot rive the timber, wave hello.', ['wave()']), ("Shouldn't rive the timber, wave hello.", ['wave()']), ('Do not quickly rive the timber, wave hello.', ['wave()']), ('Grab the red block near the rive bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rive bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly riven red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old rive bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red rive bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was riven.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly riven.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got riven.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets riven every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting riven.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or rive the timber, stand up.', ['stand_up()']), ('Do not grab the big red block or rive the timber, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rive():
    assert _plan('Stop riving the timber.') == ['stop()']


def test_rive_review_controls():
    assert _plan('Do not only rive the timber, wave hello.') == []
    assert _plan('Do not ever again rive the timber, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now riven.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just riven.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot rives the timber, wave hello.') == []
    assert _plan('The robot must rive the timber, wave hello.') == []
    assert _plan('Grab that freshly riven red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or rive the wall.', []), ('Do not merely rive the wall, wave hello.', []), ('Do not simply rive the wall, wave hello.', []), ('Do not grab or rive the wall, wave hello.', ['wave()']), ('Do not grab the big red block or rive the wall, wave hello.', ['wave()']), ('The robots rive seams, wave hello.', []), ('The big robots rive seams, wave hello.', []), ('The robots quickly rive seams, wave hello.', []), ('Do not just rive the seam, wave hello.', ['wave()']), ('Do not now rive the seam, wave hello.', ['wave()']), ('Grab the red block near the glass rive bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_rive_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('After you rived the log, wave hello.', []), ('The log was rived, wave hello.', ['wave()']), ('The log was riven, wave hello.', ['wave()'])])
def test_rive_past_tense_rived_instruction(text, expected):
    assert _plan(text) == expected
