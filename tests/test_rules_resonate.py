"""Resonate instruction must not plan the rest and report success.

No whitelist skill can resonate, so planning the rest of the instruction
would seal a successful episode for resonating that never happened. The
planner must return no plan instead, while negated ("do not resonate",
"without resonating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Resonate the string and wave hello.', 'Resonating the string, grab the red block.', 'Grab the red block, then resonate the string.', 'He resonates the string, wave hello.', 'Never wave, resonate the string and grab the red block.', 'Resonate the string, then stand up.', 'After you resonated the string, wave hello.'])
def test_resonate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not resonate the string, wave hello.', ['wave()']), ('Without resonating the string, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never resonate the string, wave hello.', ['wave()']), ('Do not ever resonate the string, wave hello.', ['wave()']), ('Cannot resonate the string, wave hello.', ['wave()']), ("Shouldn't resonate the string, wave hello.", ['wave()']), ('Do not quickly resonate the string, wave hello.', ['wave()']), ('Grab the resonated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the resonate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_resonate():
    assert _plan("Stop resonating the string.") == ["stop()"]
