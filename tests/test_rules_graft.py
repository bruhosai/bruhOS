"""Graft instruction must not plan the rest and report success.

No whitelist skill can graft, so planning the rest of the instruction
would seal a successful episode for grafting that never happened. The
planner must return no plan instead, while negated ("do not graft",
"without grafting", coordinated "do not grab or graft"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
graft bin", "my red graft bin", "the freshly grafted red block") --
and passive descriptions ("the red block that was grafted", "was freshly
grafted", "that got grafted", "that is getting grafted") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Graft the branch and wave hello.', 'Grafting the branch, grab the red block.', 'Grab the red block, then graft the branch.', 'He grafts the branch, wave hello.', 'Never wave, graft the branch and grab the red block.', 'Graft the branch, then stand up.'])
def test_graft_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not graft the branch, wave hello.', ['wave()']), ('Without grafting the branch, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never graft the branch, wave hello.', ['wave()']), ('Do not ever graft the branch, wave hello.', ['wave()']), ('Cannot graft the branch, wave hello.', ['wave()']), ("Shouldn't graft the branch, wave hello.", ['wave()']), ('Do not quickly graft the branch, wave hello.', ['wave()']), ('Grab the red block near the graft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red graft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly grafted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new graft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red graft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was grafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly grafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got grafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets grafted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting grafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or graft the branch, stand up.', ['stand_up()']), ('Do not grab the big red block or graft the branch, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_graft():
    assert _plan('Stop grafting the branch.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot grafts the branch, wave hello.', []), ('The robot must graft the branch, wave hello.', []), ('My robot grafts the branch, wave hello.', []), ('Grab that freshly grafted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again graft the branch, wave hello.', ['wave()']), ('Do not only graft the branch, wave hello.', []), ('Grab the red block near the big shiny new red graft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just grafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now grafted.', ['walk_toward(target=red_block)', 'grab()'])])
def test_graft_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
