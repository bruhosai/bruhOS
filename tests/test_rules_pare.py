"""Pare instruction must not plan the rest and report success.

No whitelist skill can pare, so planning the rest of the instruction
would seal a successful episode for paring that never happened. The
planner must return no plan instead, while negated ("do not pare",
"without paring", coordinated "do not grab or pare"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old pare bin", "my red pare bin", "the freshly pared red block") --
and passive descriptions ("the red block that was pared", "was just
pared", "that got pared", "that is getting pared") plan exactly as
before, and stop still wins. "Do not only pare ..." stays an
instruction; "do not ever again pare ..." does not. The noun
exemption never covers a subject verb phrase ("The robot pares
the leather", "The robot must pare the leather"), while the demonstrative form
"Grab that freshly pared red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pare the leather and wave hello.', 'Paring the leather, grab the red block.', 'Grab the red block, then pare the leather.', 'He pares the leather, wave hello.', 'Never wave, pare the leather and grab the red block.', 'Pare the leather, then stand up.'])
def test_pare_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pare the leather, wave hello.', ['wave()']), ('Without paring the leather, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pare the leather, wave hello.', ['wave()']), ('Do not ever pare the leather, wave hello.', ['wave()']), ('Cannot pare the leather, wave hello.', ['wave()']), ("Shouldn't pare the leather, wave hello.", ['wave()']), ('Do not quickly pare the leather, wave hello.', ['wave()']), ('Grab the red block near the pare bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pare bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly pared red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old pare bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pare bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was pared.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly pared.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got pared.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets pared every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting pared.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pare the leather, stand up.', ['stand_up()']), ('Do not grab the big red block or pare the leather, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pare():
    assert _plan('Stop paring the leather.') == ['stop()']


def test_pare_review_controls():
    assert _plan('Do not only pare the leather, wave hello.') == []
    assert _plan('Do not ever again pare the leather, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now pared.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just pared.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot pares the leather, wave hello.') == []
    assert _plan('The robot must pare the leather, wave hello.') == []
    assert _plan('Grab that freshly pared red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pare the wall.', []), ('Do not merely pare the wall, wave hello.', []), ('Do not simply pare the wall, wave hello.', []), ('Do not grab or pare the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pare the wall, wave hello.', ['wave()']), ('The robots pare seams, wave hello.', []), ('The big robots pare seams, wave hello.', []), ('The robots quickly pare seams, wave hello.', []), ('Do not just pare the seam, wave hello.', ['wave()']), ('Do not now pare the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pare bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_pare_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
