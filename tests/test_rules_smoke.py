"""Smoke instruction must not plan the rest and report success.

No whitelist skill can smoke, so planning the rest of the instruction
would seal a successful episode for smoking that never happened. The
planner must return no plan instead, while negated ("do not smoke",
"without smoking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Smoke the salmon and wave hello.', 'Smoking the salmon, grab the red block.', 'Grab the red block, then smoke the salmon.', 'He smokes the salmon, wave hello.', 'Never wave, smoke the salmon and grab the red block.', 'Smoke the salmon, then stand up.'])
def test_smoke_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not smoke the salmon, wave hello.', ['wave()']), ('Without smoking the salmon, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never smoke the salmon, wave hello.', ['wave()']), ('Do not ever smoke the salmon, wave hello.', ['wave()']), ('Cannot smoke the salmon, wave hello.', ['wave()']), ("Shouldn't smoke the salmon, wave hello.", ['wave()']), ('Do not quickly smoke the salmon, wave hello.', ['wave()']), ('Grab the red block near the smoke.', ['walk_toward(target=red_block)', 'grab()']), ('Wave hello through the cigarette smoke.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_smoke():
    assert _plan('Stop smoking the salmon.') == ["stop()"]
