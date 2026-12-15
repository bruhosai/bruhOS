"""Blacksmith instruction must not plan the rest and report success.

No whitelist skill can blacksmith, so planning the rest of the instruction
would seal a successful episode for blacksmithing that never happened. The
planner must return no plan instead, while negated ("do not blacksmith",
"without blacksmithing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Blacksmith the horseshoe and wave hello.', 'Blacksmithing the horseshoe, grab the red block.', 'Grab the red block, then blacksmith the horseshoe.', 'He blacksmiths the horseshoe, wave hello.', 'Never wave, blacksmith the horseshoe and grab the red block.', 'Blacksmith the horseshoe, then stand up.', 'After you blacksmithed the horseshoe, wave hello.'])
def test_blacksmith_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not blacksmith the horseshoe, wave hello.', ['wave()']), ('Without blacksmithing the horseshoe, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never blacksmith the horseshoe, wave hello.', ['wave()']), ('Do not ever blacksmith the horseshoe, wave hello.', ['wave()']), ('Cannot blacksmith the horseshoe, wave hello.', ['wave()']), ("Shouldn't blacksmith the horseshoe, wave hello.", ['wave()']), ('Do not quickly blacksmith the horseshoe, wave hello.', ['wave()']), ('Grab the blacksmithed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the blacksmithed horseshoe.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blacksmith():
    assert _plan("Stop blacksmithing the horseshoe.") == ["stop()"]
