"""Trepan instruction must not plan the rest and report success.

No whitelist skill can trepan, so planning the rest of the instruction
would seal a successful episode for trepanning that never happened. The
planner must return no plan instead, while negated ("do not trepan",
"without trepanning") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Trepan the plate and wave hello.', 'Trepanning the plate, grab the red block.', 'Grab the red block, then trepan the plate.', 'He trepans the plate, wave hello.', 'Never wave, trepan the plate and grab the red block.', 'Trepan the plate, then stand up.', 'After you trepanned the plate, wave hello.'])
def test_trepan_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not trepan the plate, wave hello.', ['wave()']), ('Without trepanning the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never trepan the plate, wave hello.', ['wave()']), ('Do not ever trepan the plate, wave hello.', ['wave()']), ('Cannot trepan the plate, wave hello.', ['wave()']), ("Shouldn't trepan the plate, wave hello.", ['wave()']), ('Do not quickly trepan the plate, wave hello.', ['wave()']), ('Grab the trepanned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the trepanned plate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_trepan():
    assert _plan("Stop trepanning the plate.") == ["stop()"]
