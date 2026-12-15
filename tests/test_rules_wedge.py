"""Wedge instruction must not plan the rest and report success.

No whitelist skill can wedge, so planning the rest of the instruction
would seal a successful episode for wedging that never happened. The
planner must return no plan instead, while negated ("do not wedge",
"without wedging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Wedge the clay and wave hello.', 'Wedging the clay, grab the red block.', 'Grab the red block, then wedge the clay.', 'He wedges the clay, wave hello.', 'Never wave, wedge the clay and grab the red block.', 'Wedge the clay, then stand up.', 'After you wedged the clay, wave hello.'])
def test_wedge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not wedge the clay, wave hello.', ['wave()']), ('Without wedging the clay, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never wedge the clay, wave hello.', ['wave()']), ('Do not ever wedge the clay, wave hello.', ['wave()']), ('Cannot wedge the clay, wave hello.', ['wave()']), ("Shouldn't wedge the clay, wave hello.", ['wave()']), ('Do not quickly wedge the clay, wave hello.', ['wave()']), ('Grab the wedged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the wedged clay.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_wedge():
    assert _plan("Stop wedging the clay.") == ["stop()"]
