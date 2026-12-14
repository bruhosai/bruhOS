"""Drain instruction must not plan the rest and report success.

No whitelist skill can drain, so planning the rest of the instruction
would seal a successful episode for draining that never happened. The
planner must return no plan instead, while negated ("do not drain",
"without draining") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Drain the pasta and wave hello.', 'Draining the pasta, grab the red block.', 'Grab the red block, then drain the pasta.', 'He drains the pasta, wave hello.', 'Never wave, drain the pasta and grab the red block.', 'Drain the pasta, then stand up.', 'After you drained the pasta, wave hello.'])
def test_drain_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not drain the pasta, wave hello.', ['wave()']), ('Without draining the pasta, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never drain the pasta, wave hello.', ['wave()']), ('Do not ever drain the pasta, wave hello.', ['wave()']), ('Cannot drain the pasta, wave hello.', ['wave()']), ("Shouldn't drain the pasta, wave hello.", ['wave()']), ('Do not quickly drain the pasta, wave hello.', ['wave()']), ('Grab the drain red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the drained red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_drain():
    assert _plan("Stop draining the pasta.") == ["stop()"]
