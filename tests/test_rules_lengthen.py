"""Lengthen instruction must not plan the rest and report success.

No whitelist skill can lengthen, so planning the rest of the instruction
would seal a successful episode for lengthening that never happened. The
planner must return no plan instead, while negated ("do not lengthen",
"without lengthening") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Lengthen the rope and wave hello.', 'Lengthening the rope, grab the red block.', 'Grab the red block, then lengthen the rope.', 'He lengthens the rope, wave hello.', 'Never wave, lengthen the rope and grab the red block.', 'Lengthen the rope, then stand up.', 'After you lengthened the rope, wave hello.'])
def test_lengthen_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not lengthen the rope, wave hello.', ['wave()']), ('Without lengthening the rope, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never lengthen the rope, wave hello.', ['wave()']), ('Do not ever lengthen the rope, wave hello.', ['wave()']), ('Cannot lengthen the rope, wave hello.', ['wave()']), ("Shouldn't lengthen the rope, wave hello.", ['wave()']), ('Do not quickly lengthen the rope, wave hello.', ['wave()']), ('Grab the lengthened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the lengthened rope.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lengthen():
    assert _plan("Stop lengthening the rope.") == ["stop()"]
