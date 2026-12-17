"""Atomize instruction must not plan the rest and report success.

No whitelist skill can atomize, so planning the rest of the instruction
would seal a successful episode for atomizing that never happened. The
planner must return no plan instead, while negated ("do not atomize",
"without atomizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Atomize the block and wave hello.', 'Atomizeing the block, grab the red block.', 'Grab the red block, then atomize the block.', 'He atomizes the block, wave hello.', 'Never wave, atomize the block and grab the red block.', 'Atomize the block, then stand up.', 'After you atomized the block, wave hello.'])
def test_atomize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not atomize the block, wave hello.', ['wave()']), ('Without atomizing the block, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never atomize the block, wave hello.', ['wave()']), ('Do not ever atomize the block, wave hello.', ['wave()']), ('Cannot atomize the block, wave hello.', ['wave()']), ("Shouldn't atomize the block, wave hello.", ['wave()']), ('Do not quickly atomize the block, wave hello.', ['wave()']), ('Grab the atomized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the atomize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_atomize():
    assert _plan("Stop atomizing the block.") == ["stop()"]
