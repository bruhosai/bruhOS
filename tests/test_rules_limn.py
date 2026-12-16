"""Limn instruction must not plan the rest and report success.

No whitelist skill can limn, so planning the rest of the instruction
would seal a successful episode for limning that never happened. The
planner must return no plan instead, while negated ("do not limn",
"without limning", coordinated "do not grab or limn"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old limn bin", "my red limn bin", "the freshly limned red block") --
and passive descriptions ("the red block that was limned", "was just
limned", "that got limned", "that is getting limned") plan exactly as
before, and stop still wins. "Do not only limn ..." stays an
instruction; "do not ever again limn ..." does not. The noun
exemption never covers a subject verb phrase ("The robot limns
the portrait", "The robot must limn the portrait"), while the demonstrative form
"Grab that freshly limned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Limn the portrait and wave hello.', 'Limning the portrait, grab the red block.', 'Grab the red block, then limn the portrait.', 'He limns the portrait, wave hello.', 'Never wave, limn the portrait and grab the red block.', 'Limn the portrait, then stand up.'])
def test_limn_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not limn the portrait, wave hello.', ['wave()']), ('Without limning the portrait, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never limn the portrait, wave hello.', ['wave()']), ('Do not ever limn the portrait, wave hello.', ['wave()']), ('Cannot limn the portrait, wave hello.', ['wave()']), ("Shouldn't limn the portrait, wave hello.", ['wave()']), ('Do not quickly limn the portrait, wave hello.', ['wave()']), ('Grab the red block near the limn bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red limn bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly limned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old limn bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red limn bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was limned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly limned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got limned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets limned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting limned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or limn the portrait, stand up.', ['stand_up()']), ('Do not grab the big red block or limn the portrait, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_limn():
    assert _plan('Stop limning the portrait.') == ['stop()']


def test_limn_review_controls():
    assert _plan('Do not only limn the portrait, wave hello.') == []
    assert _plan('Do not ever again limn the portrait, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now limned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just limned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot limns the portrait, wave hello.') == []
    assert _plan('The robot must limn the portrait, wave hello.') == []
    assert _plan('Grab that freshly limned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or limn the wall.', []), ('Do not merely limn the wall, wave hello.', []), ('Do not simply limn the wall, wave hello.', []), ('Do not solely limn the wall, wave hello.', []), ('Do not grab or limn the wall, wave hello.', ['wave()']), ('Do not grab the big red block or limn the wall, wave hello.', ['wave()']), ('The robots limn seams, wave hello.', []), ('The big robots limn seams, wave hello.', []), ('The robots quickly limn seams, wave hello.', []), ('Do not just limn the seam, wave hello.', ['wave()']), ('Do not now limn the seam, wave hello.', ['wave()']), ('Grab the red block near the glass limn bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children limn hides, wave hello.', []), ('The robots do limn hides, wave hello.', []), ('Do not grab the block, wave or limn the wall, stand up.', [])])
def test_limn_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
