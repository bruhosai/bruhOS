"""Pollinate instruction must not plan the rest and report success.

No whitelist skill can pollinate, so planning the rest of the instruction
would seal a successful episode for pollinating that never happened. The
planner must return no plan instead, while negated ("do not pollinate",
"without pollinating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pollinate the flowers and wave hello.', 'Pollinating the flowers, grab the red block.', 'Grab the red block, then pollinate the flowers.', 'He pollinates the flowers, wave hello.', 'Never wave, pollinate the flowers and grab the red block.', 'Pollinate the flowers, then stand up.', 'After you pollinated the flowers, wave hello.'])
def test_pollinate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pollinate the flowers, wave hello.', ['wave()']), ('Without pollinating the flowers, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pollinate the flowers, wave hello.', ['wave()']), ('Do not ever pollinate the flowers, wave hello.', ['wave()']), ('Cannot pollinate the flowers, wave hello.', ['wave()']), ("Shouldn't pollinate the flowers, wave hello.", ['wave()']), ('Do not quickly pollinate the flowers, wave hello.', ['wave()']), ('Grab the pollinated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the pollinate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pollinate():
    assert _plan("Stop pollinating the flowers.") == ["stop()"]
