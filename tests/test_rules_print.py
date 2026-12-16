"""Print instruction must not plan the rest and report success.

No whitelist skill can print, so planning the rest of the instruction
would seal a successful episode for printing that never happened. The
planner must return no plan instead, while negated ("do not print",
"without printing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Print the report and wave hello.', 'Printing the report, grab the red block.', 'Grab the red block, then print the report.', 'He prints the report, wave hello.', 'Never wave, print the report and grab the red block.', 'Print the report, then stand up.'])
def test_print_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not print the report, wave hello.', ['wave()']), ('Without printing the report, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never print the report, wave hello.', ['wave()']), ('Do not ever print the report, wave hello.', ['wave()']), ('Cannot print the report, wave hello.', ['wave()']), ("Shouldn't print the report, wave hello.", ['wave()']), ('Do not quickly print the report, wave hello.', ['wave()']), ('Grab the red block near the print.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the block with print on it, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_print():
    assert _plan('Stop printing the report.') == ["stop()"]
