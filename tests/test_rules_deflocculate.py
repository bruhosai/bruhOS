"""Deflocculate instruction must not plan the rest and report success.

No whitelist skill can deflocculate, so planning the rest of the instruction
would seal a successful episode for deflocculating that never happened. The
planner must return no plan instead, while negated ("do not deflocculate",
"without deflocculating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Deflocculate the slip and wave hello.', 'Deflocculating the slip, grab the red block.', 'Grab the red block, then deflocculate the slip.', 'He deflocculates the slip, wave hello.', 'Never wave, deflocculate the slip and grab the red block.', 'Deflocculate the slip, then stand up.', 'After you deflocculated the slip, wave hello.'])
def test_deflocculate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not deflocculate the slip, wave hello.', ['wave()']), ('Without deflocculating the slip, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never deflocculate the slip, wave hello.', ['wave()']), ('Do not ever deflocculate the slip, wave hello.', ['wave()']), ('Cannot deflocculate the slip, wave hello.', ['wave()']), ("Shouldn't deflocculate the slip, wave hello.", ['wave()']), ('Do not quickly deflocculate the slip, wave hello.', ['wave()']), ('Grab the deflocculated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the deflocculated slip.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_deflocculate():
    assert _plan("Stop deflocculating the slip.") == ["stop()"]
