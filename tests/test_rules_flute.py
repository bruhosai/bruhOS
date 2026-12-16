"""Flute instruction must not plan the rest and report success.

No whitelist skill can flute, so planning the rest of the instruction
would seal a successful episode for fluting that never happened. The
planner must return no plan instead, while negated ("do not flute",
"without fluting", coordinated "do not grab or flute"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old flute bin", "my red flute bin", "the freshly fluted red block") --
and passive descriptions ("the red block that was fluted", "was just
fluted", "that got fluted", "that is getting fluted") plan exactly as
before, and stop still wins. "Do not only flute ..." stays an
instruction; "do not ever again flute ..." does not. The noun
exemption never covers a subject verb phrase ("The robot flutes
the pastry", "The robot must flute the pastry"), while the demonstrative form
"Grab that freshly fluted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flute the pastry and wave hello.', 'Fluting the pastry, grab the red block.', 'Grab the red block, then flute the pastry.', 'He flutes the pastry, wave hello.', 'Never wave, flute the pastry and grab the red block.', 'Flute the pastry, then stand up.'])
def test_flute_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flute the pastry, wave hello.', ['wave()']), ('Without fluting the pastry, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flute the pastry, wave hello.', ['wave()']), ('Do not ever flute the pastry, wave hello.', ['wave()']), ('Cannot flute the pastry, wave hello.', ['wave()']), ("Shouldn't flute the pastry, wave hello.", ['wave()']), ('Do not quickly flute the pastry, wave hello.', ['wave()']), ('Grab the red block near the flute bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red flute bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly fluted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old flute bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red flute bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was fluted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly fluted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got fluted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets fluted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting fluted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or flute the pastry, stand up.', ['stand_up()']), ('Do not grab the big red block or flute the pastry, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flute():
    assert _plan('Stop fluting the pastry.') == ['stop()']


def test_flute_review_controls():
    assert _plan('Do not only flute the pastry, wave hello.') == []
    assert _plan('Do not ever again flute the pastry, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now fluted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just fluted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot flutes the pastry, wave hello.') == []
    assert _plan('The robot must flute the pastry, wave hello.') == []
    assert _plan('Grab that freshly fluted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or flute the wall.', []), ('Do not merely flute the wall, wave hello.', []), ('Do not simply flute the wall, wave hello.', []), ('Do not solely flute the wall, wave hello.', []), ('Do not grab or flute the wall, wave hello.', ['wave()']), ('Do not grab the big red block or flute the wall, wave hello.', ['wave()']), ('The robots flute seams, wave hello.', []), ('The big robots flute seams, wave hello.', []), ('The robots quickly flute seams, wave hello.', []), ('Do not just flute the seam, wave hello.', ['wave()']), ('Do not now flute the seam, wave hello.', ['wave()']), ('Grab the red block near the glass flute bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children flute hides, wave hello.', []), ('The robots do flute hides, wave hello.', []), ('Do not grab the block, wave or flute the wall, stand up.', [])])
def test_flute_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
