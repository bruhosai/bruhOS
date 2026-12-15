"""Gouge instruction must not plan the rest and report success.

No whitelist skill can gouge, so planning the rest of the instruction
would seal a successful episode for gouging that never happened. The
planner must return no plan instead, while negated ("do not gouge",
"without gouging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Gouge the surface and wave hello.', 'Gougeping the surface, grab the red block.', 'Grab the red block, then gouge the surface.', 'He gouges the surface, wave hello.', 'Never wave, gouge the surface and grab the red block.', 'Gouge the surface, then stand up.', 'After you gouged the surface, wave hello.'])
def test_gouge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not gouge the surface, wave hello.', ['wave()']), ('Without gouging the surface, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never gouge the surface, wave hello.', ['wave()']), ('Do not ever gouge the surface, wave hello.', ['wave()']), ('Cannot gouge the surface, wave hello.', ['wave()']), ("Shouldn't gouge the surface, wave hello.", ['wave()']), ('Do not quickly gouge the surface, wave hello.', ['wave()']), ('Grab the gouged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the gouge.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_gouge():
    assert _plan("Stop gouging the surface.") == ["stop()"]
