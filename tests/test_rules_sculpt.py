"""Sculpt instruction must not plan the rest and report success.

No whitelist skill can sculpt, so planning the rest of the instruction
would seal a successful episode for sculpting that never happened. The
planner must return no plan instead, while negated ("do not sculpt",
"without sculpting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sculpt the clay and wave hello.', 'Sculpting the clay, grab the red block.', 'Grab the red block, then sculpt the clay.', 'He sculpts the clay, wave hello.', 'Never wave, sculpt the clay and grab the red block.', 'Sculpt the clay, then stand up.'])
def test_sculpt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sculpt the clay, wave hello.', ['wave()']), ('Without sculpting the clay, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sculpt the clay, wave hello.', ['wave()']), ('Do not ever sculpt the clay, wave hello.', ['wave()']), ('Cannot sculpt the clay, wave hello.', ['wave()']), ("Shouldn't sculpt the clay, wave hello.", ['wave()']), ('Do not quickly sculpt the clay, wave hello.', ['wave()']), ('Grab the red block near the sculpt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sculpt bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sculpt():
    assert _plan('Stop sculpting the clay.') == ["stop()"]
