"""Caramelize instruction must not plan the rest and report success.

No whitelist skill can caramelize, so planning the rest of the instruction
would seal a successful episode for caramelizing that never happened. The
planner must return no plan instead, while negated ("do not caramelize",
"without caramelizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Caramelize the onions and wave hello.', 'Caramelizing the onions, grab the red block.', 'Grab the red block, then caramelize the onions.', 'He caramelizes the onions, wave hello.', 'Never wave, caramelize the onions and grab the red block.', 'Caramelize the onions, then stand up.', 'After you caramelized the onions, wave hello.'])
def test_caramelize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not caramelize the onions, wave hello.', ['wave()']), ('Without caramelizing the onions, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never caramelize the onions, wave hello.', ['wave()']), ('Do not ever caramelize the onions, wave hello.', ['wave()']), ('Cannot caramelize the onions, wave hello.', ['wave()']), ("Shouldn't caramelize the onions, wave hello.", ['wave()']), ('Do not quickly caramelize the onions, wave hello.', ['wave()']), ('Grab the caramelize red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the caramelized red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_caramelize():
    assert _plan("Stop caramelizing the onions.") == ["stop()"]
