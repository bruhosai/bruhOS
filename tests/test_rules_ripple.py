"""Ripple instruction must not plan the rest and report success.

No whitelist skill can ripple, so planning the rest of the instruction
would seal a successful episode for rippling that never happened. The
planner must return no plan instead, while negated ("do not ripple",
"without rippling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ripple the flax and wave hello.', 'Rippling the flax, grab the red block.', 'Grab the red block, then ripple the flax.', 'He ripples the flax, wave hello.', 'Never wave, ripple the flax and grab the red block.', 'Ripple the flax, then stand up.', 'After you rippled the flax, wave hello.'])
def test_ripple_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ripple the flax, wave hello.', ['wave()']), ('Without rippling the flax, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ripple the flax, wave hello.', ['wave()']), ('Do not ever ripple the flax, wave hello.', ['wave()']), ('Cannot ripple the flax, wave hello.', ['wave()']), ("Shouldn't ripple the flax, wave hello.", ['wave()']), ('Do not quickly ripple the flax, wave hello.', ['wave()']), ('Grab the rippled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the rippled flax.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ripple():
    assert _plan("Stop rippling the flax.") == ["stop()"]
