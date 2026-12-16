"""Arrange instruction must not plan the rest and report success.

No whitelist skill can arrange, so planning the rest of the instruction
would seal a successful episode for arranging that never happened. The
planner must return no plan instead, while negated ("do not arrange",
"without arranging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Arrange the blocks on the shelf and wave hello.', 'Arranging the blocks on the shelf, grab the red block.', 'Grab the red block, then arrange the blocks on the shelf.', 'He arranges the blocks on the shelf, wave hello.', 'Never wave, arrange the blocks on the shelf and grab the red block.', 'Arrange the blocks on the shelf, then stand up.'])
def test_arrange_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not arrange the blocks on the shelf, wave hello.', ['wave()']), ('Without arranging the blocks on the shelf, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never arrange the blocks on the shelf, wave hello.', ['wave()']), ('Do not ever arrange the blocks on the shelf, wave hello.', ['wave()']), ('Cannot arrange the blocks on the shelf, wave hello.', ['wave()']), ("Shouldn't arrange the blocks on the shelf, wave hello.", ['wave()']), ('Do not quickly arrange the blocks on the shelf, wave hello.', ['wave()']), ('Grab the red block near the arranged blocks.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_arrange():
    assert _plan('Stop arranging the blocks on the shelf.') == ["stop()"]
