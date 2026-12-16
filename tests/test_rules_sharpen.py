"""Sharpen instruction must not plan the rest and report success.

No whitelist skill can sharpen, so planning the rest of the instruction
would seal a successful episode for sharpening that never happened. The
planner must return no plan instead, while negated ("do not sharpen",
"without sharpening") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sharpen the knife and wave hello.', 'Sharpening the knife, grab the red block.', 'Grab the red block, then sharpen the knife.', 'He sharpens the knife, wave hello.', 'Never wave, sharpen the knife and grab the red block.', 'Sharpen the knife, then stand up.'])
def test_sharpen_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sharpen the knife, wave hello.', ['wave()']), ('Without sharpening the knife, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sharpen the knife, wave hello.', ['wave()']), ('Do not ever sharpen the knife, wave hello.', ['wave()']), ('Cannot sharpen the knife, wave hello.', ['wave()']), ("Shouldn't sharpen the knife, wave hello.", ['wave()']), ('Do not quickly sharpen the knife, wave hello.', ['wave()']), ('Grab the red block near the sharpen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sharpened red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sharpen():
    assert _plan('Stop sharpening the knife.') == ["stop()"]
