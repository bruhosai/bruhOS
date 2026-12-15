"""Flocculate instruction must not plan the rest and report success.

No whitelist skill can flocculate, so planning the rest of the instruction
would seal a successful episode for flocculating that never happened. The
planner must return no plan instead, while negated ("do not flocculate",
"without flocculating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flocculate the suspension and wave hello.', 'Flocculating the suspension, grab the red block.', 'Grab the red block, then flocculate the suspension.', 'He flocculates the suspension, wave hello.', 'Never wave, flocculate the suspension and grab the red block.', 'Flocculate the suspension, then stand up.', 'After you flocculated the suspension, wave hello.'])
def test_flocculate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flocculate the suspension, wave hello.', ['wave()']), ('Without flocculating the suspension, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flocculate the suspension, wave hello.', ['wave()']), ('Do not ever flocculate the suspension, wave hello.', ['wave()']), ('Cannot flocculate the suspension, wave hello.', ['wave()']), ("Shouldn't flocculate the suspension, wave hello.", ['wave()']), ('Do not quickly flocculate the suspension, wave hello.', ['wave()']), ('Grab the flocculated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the flocculated suspension.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flocculate():
    assert _plan("Stop flocculating the suspension.") == ["stop()"]
