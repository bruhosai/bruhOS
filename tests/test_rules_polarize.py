"""Polarize instruction must not plan the rest and report success.

No whitelist skill can polarize, so planning the rest of the instruction
would seal a successful episode for polarizing that never happened. The
planner must return no plan instead, while negated ("do not polarize",
"without polarizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Polarize the lens and wave hello.', 'Polarizing the lens, grab the red block.', 'Grab the red block, then polarize the lens.', 'He polarizes the lens, wave hello.', 'Never wave, polarize the lens and grab the red block.', 'Polarize the lens, then stand up.', 'After you polarized the lens, wave hello.'])
def test_polarize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not polarize the lens, wave hello.', ['wave()']), ('Without polarizing the lens, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never polarize the lens, wave hello.', ['wave()']), ('Do not ever polarize the lens, wave hello.', ['wave()']), ('Cannot polarize the lens, wave hello.', ['wave()']), ("Shouldn't polarize the lens, wave hello.", ['wave()']), ('Do not quickly polarize the lens, wave hello.', ['wave()']), ('Grab the polarized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the polarize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_polarize():
    assert _plan("Stop polarizing the lens.") == ["stop()"]
