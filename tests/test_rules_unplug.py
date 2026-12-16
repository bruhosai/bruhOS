"""A unplug instruction must not plan the rest and report success.

No whitelist skill can unplug, so planning the rest of the instruction
would seal a successful episode for unplugging that never happened. The
planner must return no plan instead, while negated ("do not unplug",
"without unplugging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Unplug the lamp and wave hello.', 'Unplugging the lamp, grab the red block.', 'Grab the red block, then unplug the lamp.', 'He unplugs the lamp, wave hello.', 'Never wave, unplug the lamp and grab the red block.', 'Unplug the lamp, then stand up.'])
def test_unplug_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not unplug the lamp, wave hello.', ['wave()']), ('Without unplugging the lamp, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never unplug the lamp, wave hello.', ['wave()']), ('Do not ever unplug the lamp, wave hello.', ['wave()']), ('Cannot unplug the lamp, wave hello.', ['wave()']), ("Shouldn't unplug the lamp, wave hello.", ['wave()']), ('Do not quickly unplug the lamp, wave hello.', ['wave()']), ('Do not wave or unplug the lamp, grab the red block.', ['wave()']), ('Do not jump or unplug the lamp, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Without waving or unplugging the lamp, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unplug():
    assert _plan('Stop unplugging the lamp.') == ["stop()"]
