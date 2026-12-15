"""Scour instruction must not plan the rest and report success.

No whitelist skill can scour, so planning the rest of the instruction
would seal a successful episode for scouring that never happened. The
planner must return no plan instead, while negated ("do not scour",
"without scouring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scour the wool and wave hello.', 'Scouring the wool, grab the red block.', 'Grab the red block, then scour the wool.', 'He scours the wool, wave hello.', 'Never wave, scour the wool and grab the red block.', 'Scour the wool, then stand up.', 'After you scoured the wool, wave hello.'])
def test_scour_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scour the wool, wave hello.', ['wave()']), ('Without scouring the wool, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scour the wool, wave hello.', ['wave()']), ('Do not ever scour the wool, wave hello.', ['wave()']), ('Cannot scour the wool, wave hello.', ['wave()']), ("Shouldn't scour the wool, wave hello.", ['wave()']), ('Do not quickly scour the wool, wave hello.', ['wave()']), ('Grab the scoured red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the scoured wool.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scour():
    assert _plan("Stop scouring the wool.") == ["stop()"]
