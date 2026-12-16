"""Mow instruction must not plan the rest and report success.

No whitelist skill can mow, so planning the rest of the instruction
would seal a successful episode for mowing that never happened. The
planner must return no plan instead, while negated ("do not mow",
"without mowing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mow the lawn and wave hello.', 'Mowing the lawn, grab the red block.', 'Grab the red block, then mow the lawn.', 'He mows the lawn, wave hello.', 'Never wave, mow the lawn and grab the red block.', 'Mow the lawn, then stand up.'])
def test_mow_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mow the lawn, wave hello.', ['wave()']), ('Without mowing the lawn, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mow the lawn, wave hello.', ['wave()']), ('Do not ever mow the lawn, wave hello.', ['wave()']), ('Cannot mow the lawn, wave hello.', ['wave()']), ("Shouldn't mow the lawn, wave hello.", ['wave()']), ('Do not quickly mow the lawn, wave hello.', ['wave()']), ('Grab the red block near the mowing shed.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mow():
    assert _plan('Stop mowing the lawn.') == ["stop()"]
