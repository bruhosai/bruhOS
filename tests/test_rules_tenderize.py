"""Tenderize instruction must not plan the rest and report success.

No whitelist skill can tenderize, so planning the rest of the instruction
would seal a successful episode for tenderizing that never happened. The
planner must return no plan instead, while negated ("do not tenderize",
"without tenderizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tenderize the steak and wave hello.', 'Tenderizing the steak, grab the red block.', 'Grab the red block, then tenderize the steak.', 'He tenderizes the steak, wave hello.', 'Never wave, tenderize the steak and grab the red block.', 'Tenderize the steak, then stand up.'])
def test_tenderize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tenderize the steak, wave hello.', ['wave()']), ('Without tenderizing the steak, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tenderize the steak, wave hello.', ['wave()']), ('Do not ever tenderize the steak, wave hello.', ['wave()']), ('Cannot tenderize the steak, wave hello.', ['wave()']), ("Shouldn't tenderize the steak, wave hello.", ['wave()']), ('Do not quickly tenderize the steak, wave hello.', ['wave()']), ('Grab the red block near the tenderize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tenderized red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tenderize():
    assert _plan('Stop tenderizing the steak.') == ["stop()"]
