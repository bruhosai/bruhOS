"""Alter instruction must not plan the rest and report success.

No whitelist skill can alter, so planning the rest of the instruction
would seal a successful episode for altering that never happened. The
planner must return no plan instead, while negated ("do not alter",
"without altering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Alter the garment and wave hello.', 'Altering the garment, grab the red block.', 'Grab the red block, then alter the garment.', 'He alters the garment, wave hello.', 'Never wave, alter the garment and grab the red block.', 'Alter the garment, then stand up.', 'After you altered the garment, wave hello.'])
def test_alter_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not alter the garment, wave hello.', ['wave()']), ('Without altering the garment, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never alter the garment, wave hello.', ['wave()']), ('Do not ever alter the garment, wave hello.', ['wave()']), ('Cannot alter the garment, wave hello.', ['wave()']), ("Shouldn't alter the garment, wave hello.", ['wave()']), ('Do not quickly alter the garment, wave hello.', ['wave()']), ('Grab the altered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the altered garment.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_alter():
    assert _plan("Stop altering the garment.") == ["stop()"]
