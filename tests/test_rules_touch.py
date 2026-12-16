"""Touch instruction must not plan the rest and report success.

No whitelist skill can touch, so planning the rest of the instruction
would seal a successful episode for touching that never happened. The
planner must return no plan instead, while negated ("do not touch",
"without touching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Touch the sensor and wave hello.', 'Touching the sensor, grab the red block.', 'Grab the red block, then touch the sensor.', 'He touches the sensor, wave hello.', 'Never wave, touch the sensor and grab the red block.', 'Touch the sensor, then stand up.'])
def test_touch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not touch the sensor, wave hello.', ['wave()']), ('Without touching the sensor, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never touch the sensor, wave hello.', ['wave()']), ('Do not ever touch the sensor, wave hello.', ['wave()']), ('Cannot touch the sensor, wave hello.', ['wave()']), ("Shouldn't touch the sensor, wave hello.", ['wave()']), ('Do not quickly touch the sensor, wave hello.', ['wave()']), ('Grab the red block near the touch pad.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_touch():
    assert _plan('Stop touching the sensor.') == ["stop()"]
