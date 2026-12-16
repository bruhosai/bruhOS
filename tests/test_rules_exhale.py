"""Exhale instruction must not plan the rest and report success.

No whitelist skill can exhale, so planning the rest of the instruction
would seal a successful episode for exhaling that never happened. The
planner must return no plan instead, while negated ("do not exhale",
"without exhaling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Exhale the breath and wave hello.', 'Exhaling the breath, grab the red block.', 'Grab the red block, then exhale the breath.', 'He exhales the breath, wave hello.', 'Never wave, exhale the breath and grab the red block.', 'Exhale the breath, then stand up.'])
def test_exhale_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not exhale the breath, wave hello.', ['wave()']), ('Without exhaling the breath, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never exhale the breath, wave hello.', ['wave()']), ('Do not ever exhale the breath, wave hello.', ['wave()']), ('Cannot exhale the breath, wave hello.', ['wave()']), ("Shouldn't exhale the breath, wave hello.", ['wave()']), ('Do not quickly exhale the breath, wave hello.', ['wave()']), ('Grab the red block near the exhale bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly exhaled red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_exhale():
    assert _plan('Stop exhaling the breath.') == ["stop()"]
