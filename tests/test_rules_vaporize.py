"""Vaporize instruction must not plan the rest and report success.

No whitelist skill can vaporize, so planning the rest of the instruction
would seal a successful episode for vaporizing that never happened. The
planner must return no plan instead, while negated ("do not vaporize",
"without vaporizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Vaporize the water and wave hello.', 'Vaporizing the water, grab the red block.', 'Grab the red block, then vaporize the water.', 'He vaporizes the water, wave hello.', 'Never wave, vaporize the water and grab the red block.', 'Vaporize the water, then stand up.', 'After you vaporized the water, wave hello.'])
def test_vaporize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not vaporize the water, wave hello.', ['wave()']), ('Without vaporizing the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never vaporize the water, wave hello.', ['wave()']), ('Do not ever vaporize the water, wave hello.', ['wave()']), ('Cannot vaporize the water, wave hello.', ['wave()']), ("Shouldn't vaporize the water, wave hello.", ['wave()']), ('Do not quickly vaporize the water, wave hello.', ['wave()']), ('Grab the vaporized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the vaporize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vaporize():
    assert _plan("Stop vaporizing the water.") == ["stop()"]
