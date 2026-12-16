"""Bokashi instruction must not plan the rest and report success.

No whitelist skill can bokashi, so planning the rest of the instruction
would seal a successful episode for bokashiing that never happened. The
planner must return no plan instead, while negated ("do not bokashi",
"without bokashiing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bokashi the scraps and wave hello.', 'Bokashiing the scraps, grab the red block.', 'Grab the red block, then bokashi the scraps.', 'He bokashis the scraps, wave hello.', 'Never wave, bokashi the scraps and grab the red block.', 'Bokashi the scraps, then stand up.', 'After you bokashied the scraps, wave hello.'])
def test_bokashi_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bokashi the scraps, wave hello.', ['wave()']), ('Without bokashiing the scraps, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bokashi the scraps, wave hello.', ['wave()']), ('Do not ever bokashi the scraps, wave hello.', ['wave()']), ('Cannot bokashi the scraps, wave hello.', ['wave()']), ("Shouldn't bokashi the scraps, wave hello.", ['wave()']), ('Do not quickly bokashi the scraps, wave hello.', ['wave()']), ('Grab the bokashied red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the bokashi.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bokashi():
    assert _plan("Stop bokashiing the scraps.") == ["stop()"]
