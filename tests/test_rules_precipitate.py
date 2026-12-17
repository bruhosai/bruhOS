"""Precipitate instruction must not plan the rest and report success.

No whitelist skill can precipitate, so planning the rest of the instruction
would seal a successful episode for precipitating that never happened. The
planner must return no plan instead, while negated ("do not precipitate",
"without precipitating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Precipitate the solid and wave hello.', 'Precipitating the solid, grab the red block.', 'Grab the red block, then precipitate the solid.', 'He precipitates the solid, wave hello.', 'Never wave, precipitate the solid and grab the red block.', 'Precipitate the solid, then stand up.', 'After you precipitated the solid, wave hello.'])
def test_precipitate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not precipitate the solid, wave hello.', ['wave()']), ('Without precipitating the solid, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never precipitate the solid, wave hello.', ['wave()']), ('Do not ever precipitate the solid, wave hello.', ['wave()']), ('Cannot precipitate the solid, wave hello.', ['wave()']), ("Shouldn't precipitate the solid, wave hello.", ['wave()']), ('Do not quickly precipitate the solid, wave hello.', ['wave()']), ('Grab the precipitated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the precipitate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_precipitate():
    assert _plan("Stop precipitating the solid.") == ["stop()"]
