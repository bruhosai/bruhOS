"""Organize instruction must not plan the rest and report success.

No whitelist skill can organize, so planning the rest of the instruction
would seal a successful episode for organizing that never happened. The
planner must return no plan instead, while negated ("do not organize",
"without organizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Organize the shelf and wave hello.', 'Organizing the shelf, grab the red block.', 'Grab the red block, then organize the shelf.', 'He organizes the shelf, wave hello.', 'Never wave, organize the shelf and grab the red block.', 'Organize the shelf, then stand up.'])
def test_organize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not organize the shelf, wave hello.', ['wave()']), ('Without organizing the shelf, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never organize the shelf, wave hello.', ['wave()']), ('Do not ever organize the shelf, wave hello.', ['wave()']), ('Cannot organize the shelf, wave hello.', ['wave()']), ("Shouldn't organize the shelf, wave hello.", ['wave()']), ('Do not quickly organize the shelf, wave hello.', ['wave()']), ('Grab the red block near the organized box.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_organize():
    assert _plan('Stop organizing the shelf.') == ["stop()"]
