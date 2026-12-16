"""Quench instruction must not plan the rest and report success.

No whitelist skill can quench, so planning the rest of the instruction
would seal a successful episode for quenching that never happened. The
planner must return no plan instead, while negated ("do not quench",
"without quenching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Quench the steel and wave hello.', 'Quenching the steel, grab the red block.', 'Grab the red block, then quench the steel.', 'He quenches the steel, wave hello.', 'Never wave, quench the steel and grab the red block.', 'Quench the steel, then stand up.'])
def test_quench_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not quench the steel, wave hello.', ['wave()']), ('Without quenching the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never quench the steel, wave hello.', ['wave()']), ('Do not ever quench the steel, wave hello.', ['wave()']), ('Cannot quench the steel, wave hello.', ['wave()']), ("Shouldn't quench the steel, wave hello.", ['wave()']), ('Do not quickly quench the steel, wave hello.', ['wave()']), ('Grab the thirst quenching red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_quench():
    assert _plan('Stop quenching the steel.') == ["stop()"]
