"""Uncap instruction must not plan the rest and report success.

No whitelist skill can uncap, so planning the rest of the instruction
would seal a successful episode for uncapping that never happened. The
planner must return no plan instead, while negated ("do not uncap",
"without uncapping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Uncap the honey frame and wave hello.', 'Flocculating the honey frame, grab the red block.', 'Grab the red block, then uncap the honey frame.', 'He uncaps the honey frame, wave hello.', 'Never wave, uncap the honey frame and grab the red block.', 'Uncap the honey frame, then stand up.', 'After you uncapped the honey frame, wave hello.'])
def test_uncap_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not uncap the honey frame, wave hello.', ['wave()']), ('Without uncapping the honey frame, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never uncap the honey frame, wave hello.', ['wave()']), ('Do not ever uncap the honey frame, wave hello.', ['wave()']), ('Cannot uncap the honey frame, wave hello.', ['wave()']), ("Shouldn't uncap the honey frame, wave hello.", ['wave()']), ('Do not quickly uncap the honey frame, wave hello.', ['wave()']), ('Grab the uncapped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the uncapped suspension.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_uncap():
    assert _plan("Stop uncapping the honey frame.") == ["stop()"]
