"""Coilfold instruction must not plan the rest and report success.

No whitelist skill can coilfold, so planning the rest of the instruction
would seal a successful episode for coilfolding that never happened. The
planner must return no plan instead, while negated ("do not coilfold",
"without coilfolding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Coilfold the clay and wave hello.', 'Coilfolding the clay, grab the red block.', 'Grab the red block, then coilfold the clay.', 'He coilfolds the clay, wave hello.', 'Never wave, coilfold the clay and grab the red block.', 'Coilfold the clay, then stand up.', 'After you coilfolded the clay, wave hello.'])
def test_coilfold_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not coilfold the clay, wave hello.', ['wave()']), ('Without coilfolding the clay, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never coilfold the clay, wave hello.', ['wave()']), ('Do not ever coilfold the clay, wave hello.', ['wave()']), ('Cannot coilfold the clay, wave hello.', ['wave()']), ("Shouldn't coilfold the clay, wave hello.", ['wave()']), ('Do not quickly coilfold the clay, wave hello.', ['wave()']), ('Grab the coilfolded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the coilfolded clay.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_coilfold():
    assert _plan("Stop coilfolding the clay.") == ["stop()"]
