"""Mordant instruction must not plan the rest and report success.

No whitelist skill can mordant, so planning the rest of the instruction
would seal a successful episode for mordanting that never happened. The
planner must return no plan instead, while negated ("do not mordant",
"without mordanting", coordinated "do not grab or mordant"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old mordant bin", "my red mordant bin", "the freshly mordanted red block") --
and passive descriptions ("the red block that was mordanted", "was just
mordanted", "that got mordanted", "that is getting mordanted") plan exactly as
before, and stop still wins. "Do not only mordant ..." stays an
instruction; "do not ever again mordant ..." does not. The noun
exemption never covers a subject verb phrase ("The robot mordants
the wool", "The robot must mordant the wool"), while the demonstrative form
"Grab that freshly mordanted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mordant the wool and wave hello.', 'Mordanting the wool, grab the red block.', 'Grab the red block, then mordant the wool.', 'He mordants the wool, wave hello.', 'Never wave, mordant the wool and grab the red block.', 'Mordant the wool, then stand up.'])
def test_mordant_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mordant the wool, wave hello.', ['wave()']), ('Without mordanting the wool, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mordant the wool, wave hello.', ['wave()']), ('Do not ever mordant the wool, wave hello.', ['wave()']), ('Cannot mordant the wool, wave hello.', ['wave()']), ("Shouldn't mordant the wool, wave hello.", ['wave()']), ('Do not quickly mordant the wool, wave hello.', ['wave()']), ('Grab the red block near the mordant bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red mordant bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly mordanted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old mordant bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red mordant bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was mordanted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly mordanted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got mordanted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets mordanted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting mordanted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or mordant the wool, stand up.', ['stand_up()']), ('Do not grab the big red block or mordant the wool, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mordant():
    assert _plan('Stop mordanting the wool.') == ['stop()']


def test_mordant_review_controls():
    assert _plan('Do not only mordant the wool, wave hello.') == []
    assert _plan('Do not ever again mordant the wool, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now mordanted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just mordanted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot mordants the wool, wave hello.') == []
    assert _plan('The robot must mordant the wool, wave hello.') == []
    assert _plan('Grab that freshly mordanted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots mordant seams, wave hello.', []), ('The big robots mordant seams, wave hello.', []), ('The robots quickly mordant seams, wave hello.', []), ('Do not just mordant the seam, wave hello.', ['wave()']), ('Do not now mordant the seam, wave hello.', ['wave()']), ('Grab the red block near the glass mordant bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_mordant_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or mordant the wall.', []), ('Do not merely mordant the wall, wave hello.', []), ('Do not simply mordant the wall, wave hello.', []), ('Do not grab or mordant the wall, wave hello.', ['wave()']), ('Do not grab the big red block or mordant the wall, wave hello.', ['wave()']), ('The robots mordant seams, wave hello.', []), ('The big robots mordant seams, wave hello.', []), ('The robots quickly mordant seams, wave hello.', []), ('Do not just mordant the seam, wave hello.', ['wave()']), ('Do not now mordant the seam, wave hello.', ['wave()']), ('Grab the red block near the glass mordant bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_mordant_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
