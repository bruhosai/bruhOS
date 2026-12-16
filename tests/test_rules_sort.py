"""Sort instruction must not plan the rest and report success.

No whitelist skill can sort, so planning the rest of the instruction
would seal a successful episode for sorting that never happened. The
planner must return no plan instead, while negated ("do not sort",
"without sorting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sort the laundry and wave hello.', 'Sorting the laundry, grab the red block.', 'Grab the red block, then sort the laundry.', 'He sorts the laundry, wave hello.', 'Never wave, sort the laundry and grab the red block.', 'Sort the laundry, then stand up.'])
def test_sort_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sort the laundry, wave hello.', ['wave()']), ('Without sorting the laundry, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sort the laundry, wave hello.', ['wave()']), ('Do not ever sort the laundry, wave hello.', ['wave()']), ('Cannot sort the laundry, wave hello.', ['wave()']), ("Shouldn't sort the laundry, wave hello.", ['wave()']), ('Do not quickly sort the laundry, wave hello.', ['wave()']), ('Wave hello, check the sort.', ['wave()']), ('What sort of block is it? Grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sort():
    assert _plan('Stop sorting the laundry.') == ["stop()"]
