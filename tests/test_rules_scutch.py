"""Scutch instruction must not plan the rest and report success.

No whitelist skill can scutch, so planning the rest of the instruction
would seal a successful episode for scutching that never happened. The
planner must return no plan instead, while negated ("do not scutch",
"without scutching", coordinated "do not grab or scutch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old scutch bin", "my red scutch bin", "the freshly scutched red block") --
and passive descriptions ("the red block that was scutched", "was just
scutched", "that got scutched", "that is getting scutched") plan exactly as
before, and stop still wins. "Do not only scutch ..." stays an
instruction; "do not ever again scutch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot scutches
the flax", "The robot must scutch the flax"), while the demonstrative form
"Grab that freshly scutched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scutch the flax and wave hello.', 'Scutching the flax, grab the red block.', 'Grab the red block, then scutch the flax.', 'He scutches the flax, wave hello.', 'Never wave, scutch the flax and grab the red block.', 'Scutch the flax, then stand up.'])
def test_scutch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scutch the flax, wave hello.', ['wave()']), ('Without scutching the flax, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scutch the flax, wave hello.', ['wave()']), ('Do not ever scutch the flax, wave hello.', ['wave()']), ('Cannot scutch the flax, wave hello.', ['wave()']), ("Shouldn't scutch the flax, wave hello.", ['wave()']), ('Do not quickly scutch the flax, wave hello.', ['wave()']), ('Grab the red block near the scutch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red scutch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly scutched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old scutch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red scutch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was scutched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly scutched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got scutched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets scutched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting scutched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or scutch the flax, stand up.', ['stand_up()']), ('Do not grab the big red block or scutch the flax, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scutch():
    assert _plan('Stop scutching the flax.') == ['stop()']


def test_scutch_review_controls():
    assert _plan('Do not only scutch the flax, wave hello.') == []
    assert _plan('Do not ever again scutch the flax, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now scutched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just scutched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot scutches the flax, wave hello.') == []
    assert _plan('The robot must scutch the flax, wave hello.') == []
    assert _plan('Grab that freshly scutched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or scutch the wall.', []), ('Do not merely scutch the wall, wave hello.', []), ('Do not simply scutch the wall, wave hello.', []), ('Do not solely scutch the wall, wave hello.', []), ('Do not grab or scutch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or scutch the wall, wave hello.', ['wave()']), ('The robots scutch seams, wave hello.', []), ('The big robots scutch seams, wave hello.', []), ('The robots quickly scutch seams, wave hello.', []), ('Do not just scutch the seam, wave hello.', ['wave()']), ('Do not now scutch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass scutch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children scutch hides, wave hello.', []), ('The robots do scutch hides, wave hello.', []), ('Do not grab the block, wave or scutch the wall, stand up.', [])])
def test_scutch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
