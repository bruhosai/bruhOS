"""Gather instruction must not plan the rest and report success.

No whitelist skill can gather, so planning the rest of the instruction
would seal a successful episode for gathering that never happened. The
planner must return no plan instead, while negated ("do not gather",
"without gathering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Gather the fabric and wave hello.', 'Gathering the fabric, grab the red block.', 'Grab the red block, then gather the fabric.', 'He gathers the fabric, wave hello.', 'Never wave, gather the fabric and grab the red block.', 'Gather the fabric, then stand up.', 'After you gathered the fabric, wave hello.'])
def test_gather_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not gather the fabric, wave hello.', ['wave()']), ('Without gathering the fabric, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never gather the fabric, wave hello.', ['wave()']), ('Do not ever gather the fabric, wave hello.', ['wave()']), ('Cannot gather the fabric, wave hello.', ['wave()']), ("Shouldn't gather the fabric, wave hello.", ['wave()']), ('Do not quickly gather the fabric, wave hello.', ['wave()']), ('Grab the gathered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the gathered fabric.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_gather():
    assert _plan("Stop gathering the fabric.") == ["stop()"]
