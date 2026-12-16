"""Compost instruction must not plan the rest and report success.

No whitelist skill can compost, so planning the rest of the instruction
would seal a successful episode for composting that never happened. The
planner must return no plan instead, while negated ("do not compost",
"without composting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Compost the scraps and wave hello.', 'Composting the scraps, grab the red block.', 'Grab the red block, then compost the scraps.', 'He composts the scraps, wave hello.', 'Never wave, compost the scraps and grab the red block.', 'Compost the scraps, then stand up.', 'After you composted the scraps, wave hello.'])
def test_compost_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not compost the scraps, wave hello.', ['wave()']), ('Without composting the scraps, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never compost the scraps, wave hello.', ['wave()']), ('Do not ever compost the scraps, wave hello.', ['wave()']), ('Cannot compost the scraps, wave hello.', ['wave()']), ("Shouldn't compost the scraps, wave hello.", ['wave()']), ('Do not quickly compost the scraps, wave hello.', ['wave()']), ('Grab the compost red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the composted red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_compost():
    assert _plan("Stop composting the scraps.") == ["stop()"]
