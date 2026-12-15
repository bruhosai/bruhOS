"""Wheelwright instruction must not plan the rest and report success.

No whitelist skill can wheelwright, so planning the rest of the instruction
would seal a successful episode for wheelwrighting that never happened. The
planner must return no plan instead, while negated ("do not wheelwright",
"without wheelwrighting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Wheelwright the wheel and wave hello.', 'Wheelwrighting the wheel, grab the red block.', 'Grab the red block, then wheelwright the wheel.', 'He wheelwrights the wheel, wave hello.', 'Never wave, wheelwright the wheel and grab the red block.', 'Wheelwright the wheel, then stand up.', 'After you wheelwrighted the wheel, wave hello.'])
def test_wheelwright_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not wheelwright the wheel, wave hello.', ['wave()']), ('Without wheelwrighting the wheel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never wheelwright the wheel, wave hello.', ['wave()']), ('Do not ever wheelwright the wheel, wave hello.', ['wave()']), ('Cannot wheelwright the wheel, wave hello.', ['wave()']), ("Shouldn't wheelwright the wheel, wave hello.", ['wave()']), ('Do not quickly wheelwright the wheel, wave hello.', ['wave()']), ('Grab the wheelwrighted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the wheelwrighted wheel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_wheelwright():
    assert _plan("Stop wheelwrighting the wheel.") == ["stop()"]
