"""Decorate instruction must not plan the rest and report success.

No whitelist skill can decorate, so planning the rest of the instruction
would seal a successful episode for decorating that never happened. The
planner must return no plan instead, while negated ("do not decorate",
"without decorating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Decorate the tree and wave hello.', 'Decorating the tree, grab the red block.', 'Grab the red block, then decorate the tree.', 'He decorates the tree, wave hello.', 'Never wave, decorate the tree and grab the red block.', 'Decorate the tree, then stand up.'])
def test_decorate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not decorate the tree, wave hello.', ['wave()']), ('Without decorating the tree, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never decorate the tree, wave hello.', ['wave()']), ('Do not ever decorate the tree, wave hello.', ['wave()']), ('Cannot decorate the tree, wave hello.', ['wave()']), ("Shouldn't decorate the tree, wave hello.", ['wave()']), ('Do not quickly decorate the tree, wave hello.', ['wave()']), ('Grab the red block near the decorated box.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_decorate():
    assert _plan('Stop decorating the tree.') == ["stop()"]
