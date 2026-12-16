"""Smock instruction must not plan the rest and report success.

No whitelist skill can smock, so planning the rest of the instruction
would seal a successful episode for smocking that never happened. The
planner must return no plan instead, while negated ("do not smock",
"without smocking", coordinated "do not grab or smock"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
smock bin", "my red smock bin", "the freshly smocked red block") --
and passive descriptions ("the red block that was smocked", "was just
smocked", "that got smocked", "that is getting smocked") plan exactly as
before, and stop still wins. "Do not only smock ..." stays an
instruction; "do not ever again smock ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Smock the dress and wave hello.', 'Smocking the dress, grab the red block.', 'Grab the red block, then smock the dress.', 'He smocks the dress, wave hello.', 'Never wave, smock the dress and grab the red block.', 'Smock the dress, then stand up.'])
def test_smock_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not smock the dress, wave hello.', ['wave()']), ('Without smocking the dress, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never smock the dress, wave hello.', ['wave()']), ('Do not ever smock the dress, wave hello.', ['wave()']), ('Cannot smock the dress, wave hello.', ['wave()']), ("Shouldn't smock the dress, wave hello.", ['wave()']), ('Do not quickly smock the dress, wave hello.', ['wave()']), ('Grab the red block near the smock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red smock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly smocked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new smock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red smock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was smocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly smocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got smocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets smocked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting smocked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or smock the dress, stand up.', ['stand_up()']), ('Do not grab the big red block or smock the dress, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_smock():
    assert _plan('Stop smocking the dress.') == ['stop()']


def test_smock_review_controls():
    assert _plan('Do not only smock the dress, wave hello.') == []
    assert _plan('Do not ever again smock the dress, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright smock bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now smocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just smocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got smocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again smock the dress, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot smocks the dress, wave hello.', []), ('The robot must smock the dress, wave hello.', []), ('My robot smocks the dress, wave hello.', []), ('Grab that freshly smocked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again smock the dress, wave hello.', ['wave()']), ('Do not only smock the dress, wave hello.', []), ('Grab the red block near the big shiny new red smock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just smocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now smocked.', ['walk_toward(target=red_block)', 'grab()'])])
def test_smock_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or smock the wall.', []), ('Do not merely smock the wall, wave hello.', []), ('Do not simply smock the wall, wave hello.', []), ('Do not grab or smock the wall, wave hello.', ['wave()']), ('Do not grab the big red block or smock the wall, wave hello.', ['wave()']), ('The robots smock seams, wave hello.', []), ('The big robots smock seams, wave hello.', []), ('The robots quickly smock seams, wave hello.', []), ('Do not just smock the seam, wave hello.', ['wave()']), ('Do not now smock the seam, wave hello.', ['wave()']), ('Grab the red block near the glass smock bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_smock_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
