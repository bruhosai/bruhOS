"""Deburr instruction must not plan the rest and report success.

No whitelist skill can deburr, so planning the rest of the instruction
would seal a successful episode for deburring that never happened. The
planner must return no plan instead, while negated ("do not deburr",
"without deburring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Deburr the edge and wave hello.', 'Deburring the edge, grab the red block.', 'Grab the red block, then deburr the edge.', 'He deburrs the edge, wave hello.', 'Never wave, deburr the edge and grab the red block.', 'Deburr the edge, then stand up.', 'After you deburred the edge, wave hello.'])
def test_deburr_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not deburr the edge, wave hello.', ['wave()']), ('Without deburring the edge, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never deburr the edge, wave hello.', ['wave()']), ('Do not ever deburr the edge, wave hello.', ['wave()']), ('Cannot deburr the edge, wave hello.', ['wave()']), ("Shouldn't deburr the edge, wave hello.", ['wave()']), ('Do not quickly deburr the edge, wave hello.', ['wave()']), ('Grab the deburred red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the deburr.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_deburr():
    assert _plan("Stop deburring the edge.") == ["stop()"]
