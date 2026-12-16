"""Wean instruction must not plan the rest and report success.

No whitelist skill can wean, so planning the rest of the instruction
would seal a successful episode for weaning that never happened. The
planner must return no plan instead, while negated ("do not wean",
"without weaning", coordinated "do not grab or wean"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old wean bin", "my red wean bin", "the freshly weaned red block") --
and passive descriptions ("the red block that was weaned", "was just
weaned", "that got weaned", "that is getting weaned") plan exactly as
before, and stop still wins. "Do not only wean ..." stays an
instruction; "do not ever again wean ..." does not. The noun
exemption never covers a subject verb phrase ("The robot weans
the calf", "The robot must wean the calf"), while the demonstrative form
"Grab that freshly weaned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Wean the calf and wave hello.', 'Weaning the calf, grab the red block.', 'Grab the red block, then wean the calf.', 'He weans the calf, wave hello.', 'Never wave, wean the calf and grab the red block.', 'Wean the calf, then stand up.'])
def test_wean_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not wean the calf, wave hello.', ['wave()']), ('Without weaning the calf, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never wean the calf, wave hello.', ['wave()']), ('Do not ever wean the calf, wave hello.', ['wave()']), ('Cannot wean the calf, wave hello.', ['wave()']), ("Shouldn't wean the calf, wave hello.", ['wave()']), ('Do not quickly wean the calf, wave hello.', ['wave()']), ('Grab the red block near the wean bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red wean bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly weaned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old wean bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red wean bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was weaned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly weaned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got weaned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets weaned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting weaned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wean the calf, stand up.', ['stand_up()']), ('Do not grab the big red block or wean the calf, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_wean():
    assert _plan('Stop weaning the calf.') == ['stop()']


def test_wean_review_controls():
    assert _plan('Do not only wean the calf, wave hello.') == []
    assert _plan('Do not ever again wean the calf, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now weaned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just weaned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot weans the calf, wave hello.') == []
    assert _plan('The robot must wean the calf, wave hello.') == []
    assert _plan('Grab that freshly weaned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or wean the wall.', []), ('Do not merely wean the wall, wave hello.', []), ('Do not simply wean the wall, wave hello.', []), ('Do not grab or wean the wall, wave hello.', ['wave()']), ('Do not grab the big red block or wean the wall, wave hello.', ['wave()']), ('The robots wean seams, wave hello.', []), ('The big robots wean seams, wave hello.', []), ('The robots quickly wean seams, wave hello.', []), ('Do not just wean the seam, wave hello.', ['wave()']), ('Do not now wean the seam, wave hello.', ['wave()']), ('Grab the red block near the glass wean bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_wean_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
