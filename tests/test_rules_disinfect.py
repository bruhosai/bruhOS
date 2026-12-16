"""Disinfect instruction must not plan the rest and report success.

No whitelist skill can disinfect, so planning the rest of the instruction
would seal a successful episode for disinfecting that never happened. The
planner must return no plan instead, while negated ("do not disinfect",
"without disinfecting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Disinfect the surface and wave hello.', 'Disinfecting the surface, grab the red block.', 'Grab the red block, then disinfect the surface.', 'He disinfects the surface, wave hello.', 'Never wave, disinfect the surface and grab the red block.', 'Disinfect the surface, then stand up.'])
def test_disinfect_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not disinfect the surface, wave hello.', ['wave()']), ('Without disinfecting the surface, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never disinfect the surface, wave hello.', ['wave()']), ('Do not ever disinfect the surface, wave hello.', ['wave()']), ('Cannot disinfect the surface, wave hello.', ['wave()']), ("Shouldn't disinfect the surface, wave hello.", ['wave()']), ('Do not quickly disinfect the surface, wave hello.', ['wave()']), ('Grab the red block near the disinfect bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red disinfect bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_disinfect():
    assert _plan('Stop disinfecting the surface.') == ["stop()"]
