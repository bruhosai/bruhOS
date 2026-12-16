"""Cure instruction must not plan the rest and report success.

No whitelist skill can cure, so planning the rest of the instruction
would seal a successful episode for curing that never happened. The
planner must return no plan instead, while negated ("do not cure",
"without curing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cure the ham and wave hello.', 'Curing the ham, grab the red block.', 'Grab the red block, then cure the ham.', 'He cures the ham, wave hello.', 'Never wave, cure the ham and grab the red block.', 'Cure the ham, then stand up.'])
def test_cure_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cure the ham, wave hello.', ['wave()']), ('Without curing the ham, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cure the ham, wave hello.', ['wave()']), ('Do not ever cure the ham, wave hello.', ['wave()']), ('Cannot cure the ham, wave hello.', ['wave()']), ("Shouldn't cure the ham, wave hello.", ['wave()']), ('Do not quickly cure the ham, wave hello.', ['wave()']), ('Grab the red block near the cure.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the miracle cure, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cure():
    assert _plan('Stop curing the ham.') == ["stop()"]
