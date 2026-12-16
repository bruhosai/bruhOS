"""Sprinkle instruction must not plan the rest and report success.

No whitelist skill can sprinkle, so planning the rest of the instruction
would seal a successful episode for sprinkling that never happened. The
planner must return no plan instead, while negated ("do not sprinkle",
"without sprinkling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sprinkle the seeds and wave hello.', 'Sprinkling the seeds, grab the red block.', 'Grab the red block, then sprinkle the seeds.', 'He sprinkles the seeds, wave hello.', 'Never wave, sprinkle the seeds and grab the red block.', 'Sprinkle the seeds, then stand up.'])
def test_sprinkle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sprinkle the seeds, wave hello.', ['wave()']), ('Without sprinkling the seeds, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sprinkle the seeds, wave hello.', ['wave()']), ('Do not ever sprinkle the seeds, wave hello.', ['wave()']), ('Cannot sprinkle the seeds, wave hello.', ['wave()']), ("Shouldn't sprinkle the seeds, wave hello.", ['wave()']), ('Do not quickly sprinkle the seeds, wave hello.', ['wave()']), ('Wave hello to the sprinkle.', ['wave()']), ('Grab the chocolate sprinkle red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sprinkle():
    assert _plan('Stop sprinkling the seeds.') == ["stop()"]
