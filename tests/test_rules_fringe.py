"""Fringe instruction must not plan the rest and report success.

No whitelist skill can fringe, so planning the rest of the instruction
would seal a successful episode for fringing that never happened. The
planner must return no plan instead, while negated ("do not fringe",
"without fringing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fringe the scarf and wave hello.', 'Fringing the scarf, grab the red block.', 'Grab the red block, then fringe the scarf.', 'He fringes the scarf, wave hello.', 'Never wave, fringe the scarf and grab the red block.', 'Fringe the scarf, then stand up.', 'After you fringed the scarf, wave hello.'])
def test_fringe_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fringe the scarf, wave hello.', ['wave()']), ('Without fringing the scarf, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fringe the scarf, wave hello.', ['wave()']), ('Do not ever fringe the scarf, wave hello.', ['wave()']), ('Cannot fringe the scarf, wave hello.', ['wave()']), ("Shouldn't fringe the scarf, wave hello.", ['wave()']), ('Do not quickly fringe the scarf, wave hello.', ['wave()']), ('Grab the fringed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the fringed scarf.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fringe():
    assert _plan("Stop fringing the scarf.") == ["stop()"]
