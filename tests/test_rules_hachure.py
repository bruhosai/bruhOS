"""Hachure instruction must not plan the rest and report success.

No whitelist skill can hachure, so planning the rest of the instruction
would seal a successful episode for hachuring that never happened. The
planner must return no plan instead, while negated ("do not hachure",
"without hachuring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hachure the plate and wave hello.', 'Hachuring the plate, grab the red block.', 'Grab the red block, then hachure the plate.', 'He hachures the plate, wave hello.', 'Never wave, hachure the plate and grab the red block.', 'Hachure the plate, then stand up.', 'After you hachured the plate, wave hello.'])
def test_hachure_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hachure the plate, wave hello.', ['wave()']), ('Without hachuring the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hachure the plate, wave hello.', ['wave()']), ('Do not ever hachure the plate, wave hello.', ['wave()']), ('Cannot hachure the plate, wave hello.', ['wave()']), ("Shouldn't hachure the plate, wave hello.", ['wave()']), ('Do not quickly hachure the plate, wave hello.', ['wave()']), ('Grab the hachured red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the hachured plate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hachure():
    assert _plan("Stop hachuring the plate.") == ["stop()"]
