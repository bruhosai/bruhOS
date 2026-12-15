"""Upholster instruction must not plan the rest and report success.

No whitelist skill can upholster, so planning the rest of the instruction
would seal a successful episode for upholstering that never happened. The
planner must return no plan instead, while negated ("do not upholster",
"without upholstering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Upholster the chair and wave hello.', 'Upholstering the chair, grab the red block.', 'Grab the red block, then upholster the chair.', 'He upholsters the chair, wave hello.', 'Never wave, upholster the chair and grab the red block.', 'Upholster the chair, then stand up.', 'After you upholstered the chair, wave hello.'])
def test_upholster_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not upholster the chair, wave hello.', ['wave()']), ('Without upholstering the chair, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never upholster the chair, wave hello.', ['wave()']), ('Do not ever upholster the chair, wave hello.', ['wave()']), ('Cannot upholster the chair, wave hello.', ['wave()']), ("Shouldn't upholster the chair, wave hello.", ['wave()']), ('Do not quickly upholster the chair, wave hello.', ['wave()']), ('Grab the upholstered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the upholstered chair.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_upholster():
    assert _plan("Stop upholstering the chair.") == ["stop()"]
