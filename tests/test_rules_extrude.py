"""Extrude instruction must not plan the rest and report success.

No whitelist skill can extrude, so planning the rest of the instruction
would seal a successful episode for extruding that never happened. The
planner must return no plan instead, while negated ("do not extrude",
"without extruding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Extrude the filament and wave hello.', 'Extruding the filament, grab the red block.', 'Grab the red block, then extrude the filament.', 'He extrudes the filament, wave hello.', 'Never wave, extrude the filament and grab the red block.', 'Extrude the filament, then stand up.', 'After you extruded the filament, wave hello.'])
def test_extrude_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not extrude the filament, wave hello.', ['wave()']), ('Without extruding the filament, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never extrude the filament, wave hello.', ['wave()']), ('Do not ever extrude the filament, wave hello.', ['wave()']), ('Cannot extrude the filament, wave hello.', ['wave()']), ("Shouldn't extrude the filament, wave hello.", ['wave()']), ('Do not quickly extrude the filament, wave hello.', ['wave()']), ('Grab the extruded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the extruded panel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_extrude():
    assert _plan("Stop extruding the filament.") == ["stop()"]
