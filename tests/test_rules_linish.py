"""Linish instruction must not plan the rest and report success.

No whitelist skill can linish, so planning the rest of the instruction
would seal a successful episode for linishing that never happened. The
planner must return no plan instead, while negated ("do not linish",
"without linishing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Linish the casting and wave hello.', 'Linishing the casting, grab the red block.', 'Grab the red block, then linish the casting.', 'He linishes the casting, wave hello.', 'Never wave, linish the casting and grab the red block.', 'Linish the casting, then stand up.', 'After you linished the casting, wave hello.'])
def test_linish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not linish the casting, wave hello.', ['wave()']), ('Without linishing the casting, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never linish the casting, wave hello.', ['wave()']), ('Do not ever linish the casting, wave hello.', ['wave()']), ('Cannot linish the casting, wave hello.', ['wave()']), ("Shouldn't linish the casting, wave hello.", ['wave()']), ('Do not quickly linish the casting, wave hello.', ['wave()']), ('Grab the linished red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the linished casting.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_linish():
    assert _plan("Stop linishing the casting.") == ["stop()"]
