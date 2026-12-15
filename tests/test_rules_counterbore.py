"""Counterbore instruction must not plan the rest and report success.

No whitelist skill can counterbore, so planning the rest of the instruction
would seal a successful episode for counterboring that never happened. The
planner must return no plan instead, while negated ("do not counterbore",
"without counterboring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Counterbore the hole and wave hello.', 'Counterboring the hole, grab the red block.', 'Grab the red block, then counterbore the hole.', 'He counterbores the hole, wave hello.', 'Never wave, counterbore the hole and grab the red block.', 'Counterbore the hole, then stand up.', 'After you counterbored the hole, wave hello.'])
def test_counterbore_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not counterbore the hole, wave hello.', ['wave()']), ('Without counterboring the hole, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never counterbore the hole, wave hello.', ['wave()']), ('Do not ever counterbore the hole, wave hello.', ['wave()']), ('Cannot counterbore the hole, wave hello.', ['wave()']), ("Shouldn't counterbore the hole, wave hello.", ['wave()']), ('Do not quickly counterbore the hole, wave hello.', ['wave()']), ('Grab the counterbored red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the counterbore.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_counterbore():
    assert _plan("Stop counterboring the hole.") == ["stop()"]
