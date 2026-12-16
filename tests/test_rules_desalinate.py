"""Desalinate instruction must not plan the rest and report success.

No whitelist skill can desalinate, so planning the rest of the instruction
would seal a successful episode for desalinating that never happened. The
planner must return no plan instead, while negated ("do not desalinate",
"without desalinating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Desalinate the water and wave hello.', 'Desalinating the water, grab the red block.', 'Grab the red block, then desalinate the water.', 'He desalinates the water, wave hello.', 'Never wave, desalinate the water and grab the red block.', 'Desalinate the water, then stand up.', 'After you desalinated the water, wave hello.'])
def test_desalinate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not desalinate the water, wave hello.', ['wave()']), ('Without desalinating the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never desalinate the water, wave hello.', ['wave()']), ('Do not ever desalinate the water, wave hello.', ['wave()']), ('Cannot desalinate the water, wave hello.', ['wave()']), ("Shouldn't desalinate the water, wave hello.", ['wave()']), ('Do not quickly desalinate the water, wave hello.', ['wave()']), ('Grab the desalinated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the desalinate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_desalinate():
    assert _plan("Stop desalinating the water.") == ["stop()"]
