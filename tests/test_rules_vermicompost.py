"""Vermicompost instruction must not plan the rest and report success.

No whitelist skill can vermicompost, so planning the rest of the instruction
would seal a successful episode for vermicomposting that never happened. The
planner must return no plan instead, while negated ("do not vermicompost",
"without vermicomposting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Vermicompost the bedding and wave hello.', 'Vermicomposting the bedding, grab the red block.', 'Grab the red block, then vermicompost the bedding.', 'He vermicomposts the bedding, wave hello.', 'Never wave, vermicompost the bedding and grab the red block.', 'Vermicompost the bedding, then stand up.', 'After you vermicomposted the bedding, wave hello.'])
def test_vermicompost_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not vermicompost the bedding, wave hello.', ['wave()']), ('Without vermicomposting the bedding, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never vermicompost the bedding, wave hello.', ['wave()']), ('Do not ever vermicompost the bedding, wave hello.', ['wave()']), ('Cannot vermicompost the bedding, wave hello.', ['wave()']), ("Shouldn't vermicompost the bedding, wave hello.", ['wave()']), ('Do not quickly vermicompost the bedding, wave hello.', ['wave()']), ('Grab the vermicomposted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the vermicomposted bedding.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vermicompost():
    assert _plan("Stop vermicomposting the bedding.") == ["stop()"]
