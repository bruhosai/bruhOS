"""Scallop instruction must not plan the rest and report success.

No whitelist skill can scallop, so planning the rest of the instruction
would seal a successful episode for scalloping that never happened. The
planner must return no plan instead, while negated ("do not scallop",
"without scalloping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scallop the edge and wave hello.', 'Scalloping the edge, grab the red block.', 'Grab the red block, then scallop the edge.', 'He scallops the edge, wave hello.', 'Never wave, scallop the edge and grab the red block.', 'Scallop the edge, then stand up.', 'After you scalloped the edge, wave hello.'])
def test_scallop_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scallop the edge, wave hello.', ['wave()']), ('Without scalloping the edge, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scallop the edge, wave hello.', ['wave()']), ('Do not ever scallop the edge, wave hello.', ['wave()']), ('Cannot scallop the edge, wave hello.', ['wave()']), ("Shouldn't scallop the edge, wave hello.", ['wave()']), ('Do not quickly scallop the edge, wave hello.', ['wave()']), ('Grab the scalloped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the scalloped edge.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scallop():
    assert _plan("Stop scalloping the edge.") == ["stop()"]
