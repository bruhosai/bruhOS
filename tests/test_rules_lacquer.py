"""Lacquer instruction must not plan the rest and report success.

No whitelist skill can lacquer, so planning the rest of the instruction
would seal a successful episode for lacquering that never happened. The
planner must return no plan instead, while negated ("do not lacquer",
"without lacquering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Lacquer the table and wave hello.', 'Lacquering the table, grab the red block.', 'Grab the red block, then lacquer the table.', 'He lacquers the table, wave hello.', 'Never wave, lacquer the table and grab the red block.', 'Lacquer the table, then stand up.', 'After you lacquered the table, wave hello.'])
def test_lacquer_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not lacquer the table, wave hello.', ['wave()']), ('Without lacquering the table, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never lacquer the table, wave hello.', ['wave()']), ('Do not ever lacquer the table, wave hello.', ['wave()']), ('Cannot lacquer the table, wave hello.', ['wave()']), ("Shouldn't lacquer the table, wave hello.", ['wave()']), ('Do not quickly lacquer the table, wave hello.', ['wave()']), ('Grab the lacquered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the lacquer.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lacquer():
    assert _plan("Stop lacquering the table.") == ["stop()"]
