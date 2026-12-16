"""Spherify instruction must not plan the rest and report success.

No whitelist skill can spherify, so planning the rest of the instruction
would seal a successful episode for spherifying that never happened. The
planner must return no plan instead, while negated ("do not spherify",
"without spherifying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Spherify the juice and wave hello.', 'Spherifying the juice, grab the red block.', 'Grab the red block, then spherify the juice.', 'He spherifies the juice, wave hello.', 'Never wave, spherify the juice and grab the red block.', 'Spherify the juice, then stand up.', 'After you spherified the juice, wave hello.'])
def test_spherify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not spherify the juice, wave hello.', ['wave()']), ('Without spherifying the juice, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never spherify the juice, wave hello.', ['wave()']), ('Do not ever spherify the juice, wave hello.', ['wave()']), ('Cannot spherify the juice, wave hello.', ['wave()']), ("Shouldn't spherify the juice, wave hello.", ['wave()']), ('Do not quickly spherify the juice, wave hello.', ['wave()']), ('Grab the spherified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the spherify.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_spherify():
    assert _plan("Stop spherifying the juice.") == ["stop()"]
