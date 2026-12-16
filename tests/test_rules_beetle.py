"""Beetle instruction must not plan the rest and report success.

No whitelist skill can beetle, so planning the rest of the instruction
would seal a successful episode for beetling that never happened. The
planner must return no plan instead, while negated ("do not beetle",
"without beetling", coordinated "do not grab or beetle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old beetle bin", "my red beetle bin", "the freshly beetled red block") --
and passive descriptions ("the red block that was beetled", "was just
beetled", "that got beetled", "that is getting beetled") plan exactly as
before, and stop still wins. "Do not only beetle ..." stays an
instruction; "do not ever again beetle ..." does not. The noun
exemption never covers a subject verb phrase ("The robot beetles
the cloth", "The robot must beetle the cloth"), while the demonstrative form
"Grab that freshly beetled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Beetle the cloth and wave hello.', 'Beetling the cloth, grab the red block.', 'Grab the red block, then beetle the cloth.', 'He beetles the cloth, wave hello.', 'Never wave, beetle the cloth and grab the red block.', 'Beetle the cloth, then stand up.'])
def test_beetle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not beetle the cloth, wave hello.', ['wave()']), ('Without beetling the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never beetle the cloth, wave hello.', ['wave()']), ('Do not ever beetle the cloth, wave hello.', ['wave()']), ('Cannot beetle the cloth, wave hello.', ['wave()']), ("Shouldn't beetle the cloth, wave hello.", ['wave()']), ('Do not quickly beetle the cloth, wave hello.', ['wave()']), ('Grab the red block near the beetle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red beetle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly beetled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old beetle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red beetle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was beetled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly beetled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got beetled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets beetled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting beetled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or beetle the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or beetle the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_beetle():
    assert _plan('Stop beetling the cloth.') == ['stop()']


def test_beetle_review_controls():
    assert _plan('Do not only beetle the cloth, wave hello.') == []
    assert _plan('Do not ever again beetle the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now beetled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just beetled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot beetles the cloth, wave hello.') == []
    assert _plan('The robot must beetle the cloth, wave hello.') == []
    assert _plan('Grab that freshly beetled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or beetle the wall.', []), ('Do not merely beetle the wall, wave hello.', []), ('Do not simply beetle the wall, wave hello.', []), ('Do not grab or beetle the wall, wave hello.', ['wave()']), ('Do not grab the big red block or beetle the wall, wave hello.', ['wave()']), ('The robots beetle seams, wave hello.', []), ('The big robots beetle seams, wave hello.', []), ('The robots quickly beetle seams, wave hello.', []), ('Do not just beetle the seam, wave hello.', ['wave()']), ('Do not now beetle the seam, wave hello.', ['wave()']), ('Grab the red block near the glass beetle bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_beetle_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
