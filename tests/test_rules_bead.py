"""Bead instruction must not plan the rest and report success.

No whitelist skill can bead, so planning the rest of the instruction
would seal a successful episode for beading that never happened. The
planner must return no plan instead, while negated ("do not bead",
"without beading", coordinated "do not grab or bead"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
bead bin", "my red bead bin", "the freshly beaded red block") --
and passive descriptions ("the red block that was beaded", "was just
beaded", "that got beaded", "that is getting beaded") plan exactly as
before, and stop still wins. "Do not only bead ..." stays an
instruction; "do not ever again bead ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bead the dress and wave hello.', 'Beading the dress, grab the red block.', 'Grab the red block, then bead the dress.', 'He beads the dress, wave hello.', 'Never wave, bead the dress and grab the red block.', 'Bead the dress, then stand up.'])
def test_bead_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bead the dress, wave hello.', ['wave()']), ('Without beading the dress, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bead the dress, wave hello.', ['wave()']), ('Do not ever bead the dress, wave hello.', ['wave()']), ('Cannot bead the dress, wave hello.', ['wave()']), ("Shouldn't bead the dress, wave hello.", ['wave()']), ('Do not quickly bead the dress, wave hello.', ['wave()']), ('Grab the red block near the bead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly beaded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was beaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly beaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got beaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets beaded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting beaded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bead the dress, stand up.', ['stand_up()']), ('Do not grab the big red block or bead the dress, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bead():
    assert _plan('Stop beading the dress.') == ['stop()']


def test_bead_review_controls():
    assert _plan('Do not only bead the dress, wave hello.') == []
    assert _plan('Do not ever again bead the dress, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright bead bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now beaded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just beaded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got beaded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again bead the dress, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot beads the dress, wave hello.', []), ('The robot must bead the dress, wave hello.', []), ('My robot beads the dress, wave hello.', []), ('Grab that freshly beaded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again bead the dress, wave hello.', ['wave()']), ('Do not only bead the dress, wave hello.', []), ('Grab the red block near the big shiny new red bead bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just beaded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now beaded.', ['walk_toward(target=red_block)', 'grab()'])])
def test_bead_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bead the wall.', []), ('Do not merely bead the wall, wave hello.', []), ('Do not simply bead the wall, wave hello.', []), ('Do not grab or bead the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bead the wall, wave hello.', ['wave()']), ('The robots bead seams, wave hello.', []), ('The big robots bead seams, wave hello.', []), ('The robots quickly bead seams, wave hello.', []), ('Do not just bead the seam, wave hello.', ['wave()']), ('Do not now bead the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bead bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_bead_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
