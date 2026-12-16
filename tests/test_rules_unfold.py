"""Unfold instruction must not plan the rest and report success.

No whitelist skill can unfold, so planning the rest of the instruction
would seal a successful episode for unfolding that never happened. The
planner must return no plan instead, while negated ("do not unfold",
"without unfolding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Unfold the cloth and wave hello.', 'Unfolding the cloth, grab the red block.', 'Grab the red block, then unfold the cloth.', 'He unfolds the cloth, wave hello.', 'Never wave, unfold the cloth and grab the red block.', 'Unfold the cloth, then stand up.'])
def test_unfold_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not unfold the cloth, wave hello.', ['wave()']), ('Without unfolding the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never unfold the cloth, wave hello.', ['wave()']), ('Do not ever unfold the cloth, wave hello.', ['wave()']), ('Cannot unfold the cloth, wave hello.', ['wave()']), ("Shouldn't unfold the cloth, wave hello.", ['wave()']), ('Do not quickly unfold the cloth, wave hello.', ['wave()']), ('Grab this unfolded red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unfold():
    assert _plan('Stop unfolding the cloth.') == ["stop()"]
