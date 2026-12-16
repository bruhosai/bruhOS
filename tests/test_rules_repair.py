"""Repair instruction must not plan the rest and report success.

No whitelist skill can repair, so planning the rest of the instruction
would seal a successful episode for repairing that never happened. The
planner must return no plan instead, while negated ("do not repair",
"without repairing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Repair the chair and wave hello.', 'Repairing the chair, grab the red block.', 'Grab the red block, then repair the chair.', 'He repairs the chair, wave hello.', 'Never wave, repair the chair and grab the red block.', 'Repair the chair, then stand up.'])
def test_repair_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not repair the chair, wave hello.', ['wave()']), ('Without repairing the chair, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never repair the chair, wave hello.', ['wave()']), ('Do not ever repair the chair, wave hello.', ['wave()']), ('Cannot repair the chair, wave hello.', ['wave()']), ("Shouldn't repair the chair, wave hello.", ['wave()']), ('Do not quickly repair the chair, wave hello.', ['wave()']), ('Grab the red block near the repair bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_repair():
    assert _plan('Stop repairing the chair.') == ["stop()"]
