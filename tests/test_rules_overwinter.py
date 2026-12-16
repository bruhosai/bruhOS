"""Overwinter instruction must not plan the rest and report success.

No whitelist skill can overwinter, so planning the rest of the instruction
would seal a successful episode for overwintering that never happened. The
planner must return no plan instead, while negated ("do not overwinter",
"without overwintering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Overwinter the plants and wave hello.', 'Overwintering the plants, grab the red block.', 'Grab the red block, then overwinter the plants.', 'He overwinters the plants, wave hello.', 'Never wave, overwinter the plants and grab the red block.', 'Overwinter the plants, then stand up.', 'After you overwintered the plants, wave hello.'])
def test_overwinter_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not overwinter the plants, wave hello.', ['wave()']), ('Without overwintering the plants, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never overwinter the plants, wave hello.', ['wave()']), ('Do not ever overwinter the plants, wave hello.', ['wave()']), ('Cannot overwinter the plants, wave hello.', ['wave()']), ("Shouldn't overwinter the plants, wave hello.", ['wave()']), ('Do not quickly overwinter the plants, wave hello.', ['wave()']), ('Grab the overwintered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the overwinter.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_overwinter():
    assert _plan("Stop overwintering the plants.") == ["stop()"]
