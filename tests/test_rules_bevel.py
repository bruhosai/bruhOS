"""Bevel instruction must not plan the rest and report success.

No whitelist skill can bevel, so planning the rest of the instruction
would seal a successful episode for beveling that never happened. The
planner must return no plan instead, while negated ("do not bevel",
"without beveling", coordinated "do not grab or bevel"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bevel bin", "my red bevel bin", "the freshly beveled red block") --
and passive descriptions ("the red block that was beveled", "was just
beveled", "that got beveled", "that is getting beveled") plan exactly as
before, and stop still wins. "Do not only bevel ..." stays an
instruction; "do not ever again bevel ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bevels
the edge", "The robot must bevel the edge"), while the demonstrative form
"Grab that freshly beveled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bevel the edge and wave hello.', 'Beveling the edge, grab the red block.', 'Grab the red block, then bevel the edge.', 'He bevels the edge, wave hello.', 'Never wave, bevel the edge and grab the red block.', 'Bevel the edge, then stand up.'])
def test_bevel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bevel the edge, wave hello.', ['wave()']), ('Without beveling the edge, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bevel the edge, wave hello.', ['wave()']), ('Do not ever bevel the edge, wave hello.', ['wave()']), ('Cannot bevel the edge, wave hello.', ['wave()']), ("Shouldn't bevel the edge, wave hello.", ['wave()']), ('Do not quickly bevel the edge, wave hello.', ['wave()']), ('Grab the red block near the bevel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bevel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly beveled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bevel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bevel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was beveled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly beveled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got beveled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets beveled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting beveled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bevel the edge, stand up.', ['stand_up()']), ('Do not grab the big red block or bevel the edge, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bevel():
    assert _plan('Stop beveling the edge.') == ['stop()']


def test_bevel_review_controls():
    assert _plan('Do not only bevel the edge, wave hello.') == []
    assert _plan('Do not ever again bevel the edge, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now beveled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just beveled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bevels the edge, wave hello.') == []
    assert _plan('The robot must bevel the edge, wave hello.') == []
    assert _plan('Grab that freshly beveled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots bevel seams, wave hello.', []), ('The big robots bevel seams, wave hello.', []), ('The robots quickly bevel seams, wave hello.', []), ('Do not just bevel the seam, wave hello.', ['wave()']), ('Do not now bevel the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bevel bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_bevel_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bevel the wall.', []), ('Do not merely bevel the wall, wave hello.', []), ('Do not simply bevel the wall, wave hello.', []), ('Do not grab or bevel the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bevel the wall, wave hello.', ['wave()'])])
def test_bevel_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
