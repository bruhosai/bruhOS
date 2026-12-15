"""Chamfer instruction must not plan the rest and report success.

No whitelist skill can chamfer, so planning the rest of the instruction
would seal a successful episode for chamfering that never happened. The
planner must return no plan instead, while negated ("do not chamfer",
"without chamfering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chamfer the edge and wave hello.', 'Chamfering the edge, grab the red block.', 'Grab the red block, then chamfer the edge.', 'He chamfers the edge, wave hello.', 'Never wave, chamfer the edge and grab the red block.', 'Chamfer the edge, then stand up.', 'After you chamfered the edge, wave hello.'])
def test_chamfer_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chamfer the edge, wave hello.', ['wave()']), ('Without chamfering the edge, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chamfer the edge, wave hello.', ['wave()']), ('Do not ever chamfer the edge, wave hello.', ['wave()']), ('Cannot chamfer the edge, wave hello.', ['wave()']), ("Shouldn't chamfer the edge, wave hello.", ['wave()']), ('Do not quickly chamfer the edge, wave hello.', ['wave()']), ('Grab the chamfered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the chamfer.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chamfer():
    assert _plan("Stop chamfering the edge.") == ["stop()"]
