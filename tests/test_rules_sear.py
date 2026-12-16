"""Sear instruction must not plan the rest and report success.

No whitelist skill can sear, so planning the rest of the instruction
would seal a successful episode for searing that never happened. The
planner must return no plan instead, while negated ("do not sear",
"without searing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sear the steak and wave hello.', 'Searing the steak, grab the red block.', 'Grab the red block, then sear the steak.', 'He sears the steak, wave hello.', 'Never wave, sear the steak and grab the red block.', 'Sear the steak, then stand up.'])
def test_sear_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sear the steak, wave hello.', ['wave()']), ('Without searing the steak, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sear the steak, wave hello.', ['wave()']), ('Do not ever sear the steak, wave hello.', ['wave()']), ('Cannot sear the steak, wave hello.', ['wave()']), ("Shouldn't sear the steak, wave hello.", ['wave()']), ('Do not quickly sear the steak, wave hello.', ['wave()']), ('Grab the red block near the sear bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sear():
    assert _plan('Stop searing the steak.') == ["stop()"]
