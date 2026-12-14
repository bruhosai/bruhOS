"""Chisel instruction must not plan the rest and report success.

No whitelist skill can chisel, so planning the rest of the instruction
would seal a successful episode for chiseling that never happened. The
planner must return no plan instead, while negated ("do not chisel",
"without chiseling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chisel the stone and wave hello.', 'Chiseling the stone, grab the red block.', 'Grab the red block, then chisel the stone.', 'He chisels the stone, wave hello.', 'Never wave, chisel the stone and grab the red block.', 'Chisel the stone, then stand up.', 'After you chiseled the stone, wave hello.'])
def test_chisel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chisel the stone, wave hello.', ['wave()']), ('Without chiseling the stone, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chisel the stone, wave hello.', ['wave()']), ('Do not ever chisel the stone, wave hello.', ['wave()']), ('Cannot chisel the stone, wave hello.', ['wave()']), ("Shouldn't chisel the stone, wave hello.", ['wave()']), ('Do not quickly chisel the stone, wave hello.', ['wave()']), ('Grab the chiseled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the chisel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chisel():
    assert _plan("Stop chiseling the stone.") == ["stop()"]
