"""Crop instruction must not plan the rest and report success.

No whitelist skill can crop, so planning the rest of the instruction
would seal a successful episode for cropping that never happened. The
planner must return no plan instead, while negated ("do not crop",
"without cropping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crop the hedge and wave hello.', 'Cropping the hedge, grab the red block.', 'Grab the red block, then crop the hedge.', 'He crops the hedge, wave hello.', 'Never wave, crop the hedge and grab the red block.', 'Crop the hedge, then stand up.', 'After you cropped the hedge, wave hello.'])
def test_crop_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crop the hedge, wave hello.', ['wave()']), ('Without cropping the hedge, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crop the hedge, wave hello.', ['wave()']), ('Do not ever crop the hedge, wave hello.', ['wave()']), ('Cannot crop the hedge, wave hello.', ['wave()']), ("Shouldn't crop the hedge, wave hello.", ['wave()']), ('Do not quickly crop the hedge, wave hello.', ['wave()']), ('Grab the cropped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the cropped hedge.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crop():
    assert _plan("Stop cropping the hedge.") == ["stop()"]
