"""Tassel instruction must not plan the rest and report success.

No whitelist skill can tassel, so planning the rest of the instruction
would seal a successful episode for tasseling that never happened. The
planner must return no plan instead, while negated ("do not tassel",
"without tasseling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tassel the scarf and wave hello.', 'Tasseling the scarf, grab the red block.', 'Grab the red block, then tassel the scarf.', 'He tassels the scarf, wave hello.', 'Never wave, tassel the scarf and grab the red block.', 'Tassel the scarf, then stand up.', 'After you tasseled the scarf, wave hello.'])
def test_tassel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tassel the scarf, wave hello.', ['wave()']), ('Without tasseling the scarf, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tassel the scarf, wave hello.', ['wave()']), ('Do not ever tassel the scarf, wave hello.', ['wave()']), ('Cannot tassel the scarf, wave hello.', ['wave()']), ("Shouldn't tassel the scarf, wave hello.", ['wave()']), ('Do not quickly tassel the scarf, wave hello.', ['wave()']), ('Grab the tasseled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the tasseled scarf.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tassel():
    assert _plan("Stop tasseling the scarf.") == ["stop()"]
