"""Reverberate instruction must not plan the rest and report success.

No whitelist skill can reverberate, so planning the rest of the instruction
would seal a successful episode for reverberating that never happened. The
planner must return no plan instead, while negated ("do not reverberate",
"without reverberating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Reverberate the sound and wave hello.', 'Reverberating the sound, grab the red block.', 'Grab the red block, then reverberate the sound.', 'He reverberates the sound, wave hello.', 'Never wave, reverberate the sound and grab the red block.', 'Reverberate the sound, then stand up.', 'After you reverberated the sound, wave hello.'])
def test_reverberate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not reverberate the sound, wave hello.', ['wave()']), ('Without reverberating the sound, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never reverberate the sound, wave hello.', ['wave()']), ('Do not ever reverberate the sound, wave hello.', ['wave()']), ('Cannot reverberate the sound, wave hello.', ['wave()']), ("Shouldn't reverberate the sound, wave hello.", ['wave()']), ('Do not quickly reverberate the sound, wave hello.', ['wave()']), ('Grab the reverberated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the reverberate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_reverberate():
    assert _plan("Stop reverberating the sound.") == ["stop()"]
