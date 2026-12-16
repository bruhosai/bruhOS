"""Blindbake instruction must not plan the rest and report success.

No whitelist skill can blindbake, so planning the rest of the instruction
would seal a successful episode for blindbaking that never happened. The
planner must return no plan instead, while negated ("do not blindbake",
"without blindbaking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Blindbake the crust and wave hello.', 'Blindbakeing the crust, grab the red block.', 'Grab the red block, then blindbake the crust.', 'He blindbakes the crust, wave hello.', 'Never wave, blindbake the crust and grab the red block.', 'Blindbake the crust, then stand up.', 'After you blindbaked the crust, wave hello.'])
def test_blindbake_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not blindbake the crust, wave hello.', ['wave()']), ('Without blindbaking the crust, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never blindbake the crust, wave hello.', ['wave()']), ('Do not ever blindbake the crust, wave hello.', ['wave()']), ('Cannot blindbake the crust, wave hello.', ['wave()']), ("Shouldn't blindbake the crust, wave hello.", ['wave()']), ('Do not quickly blindbake the crust, wave hello.', ['wave()']), ('Grab the blindbaked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the blindbake.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blindbake():
    assert _plan("Stop blindbaking the crust.") == ["stop()"]
