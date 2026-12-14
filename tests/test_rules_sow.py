"""Sow instruction must not plan the rest and report success.

No whitelist skill can sow, so planning the rest of the instruction
would seal a successful episode for sowing that never happened. The
planner must return no plan instead, while negated ("do not sow",
"without sowing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sow the seeds and wave hello.', 'Sowing the seeds, grab the red block.', 'Grab the red block, then sow the seeds.', 'He sows the seeds, wave hello.', 'Never wave, sow the seeds and grab the red block.', 'Sow the seeds, then stand up.', 'After you sowed the seeds, wave hello.'])
def test_sow_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sow the seeds, wave hello.', ['wave()']), ('Without sowing the seeds, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sow the seeds, wave hello.', ['wave()']), ('Do not ever sow the seeds, wave hello.', ['wave()']), ('Cannot sow the seeds, wave hello.', ['wave()']), ("Shouldn't sow the seeds, wave hello.", ['wave()']), ('Do not quickly sow the seeds, wave hello.', ['wave()']), ('Grab the sowed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the sow.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sow():
    assert _plan("Stop sowing the seeds.") == ["stop()"]
