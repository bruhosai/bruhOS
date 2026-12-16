"""Demolish instruction must not plan the rest and report success.

No whitelist skill can demolish, so planning the rest of the instruction
would seal a successful episode for demolishing that never happened. The
planner must return no plan instead, while negated ("do not demolish",
"without demolishing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Demolish the shed and wave hello.', 'Demolishing the shed, grab the red block.', 'Grab the red block, then demolish the shed.', 'He demolishes the shed, wave hello.', 'Never wave, demolish the shed and grab the red block.', 'Demolish the shed, then stand up.'])
def test_demolish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not demolish the shed, wave hello.', ['wave()']), ('Without demolishing the shed, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never demolish the shed, wave hello.', ['wave()']), ('Do not ever demolish the shed, wave hello.', ['wave()']), ('Cannot demolish the shed, wave hello.', ['wave()']), ("Shouldn't demolish the shed, wave hello.", ['wave()']), ('Do not quickly demolish the shed, wave hello.', ['wave()']), ('Grab the red block near the demolish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red demolish bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_demolish():
    assert _plan('Stop demolishing the shed.') == ["stop()"]
