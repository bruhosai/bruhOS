"""Spill instruction must not plan the rest and report success.

No whitelist skill can spill, so planning the rest of the instruction
would seal a successful episode for spilling that never happened. The
planner must return no plan instead, while negated ("do not spill",
"without spilling", coordinated "do not grab or spill"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
spill bin", "my red spill bin", "the freshly spilled red block") --
and passive descriptions ("the red block that was spilled", "was freshly
spilled") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Spill the milk and wave hello.', 'Spilling the milk, grab the red block.', 'Grab the red block, then spill the milk.', 'He spills the milk, wave hello.', 'Never wave, spill the milk and grab the red block.', 'Spill the milk, then stand up.', 'Spilt the juice and wave hello.'])(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not spill the milk, wave hello.', ['wave()']), ('Without spilling the milk, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never spill the milk, wave hello.', ['wave()']), ('Do not ever spill the milk, wave hello.', ['wave()']), ('Cannot spill the milk, wave hello.', ['wave()']), ("Shouldn't spill the milk, wave hello.", ['wave()']), ('Do not quickly spill the milk, wave hello.', ['wave()']), ('Grab the red block near the spill bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red spill bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly spilled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new spill bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red spill bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was spilled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly spilled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or spill the milk, stand up.', ['stand_up()']), ('Grab the red block that gets spilled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or spill the thing, stand up.', ['stand_up()']), ('Grab the red block that gets spilt.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_spill():
    assert _plan('Stop spilling the milk.') == ['stop()']
