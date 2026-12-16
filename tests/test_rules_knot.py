"""Knot instruction must not plan the rest and report success.

No whitelist skill can knot, so planning the rest of the instruction
would seal a successful episode for knotting that never happened. The
planner must return no plan instead, while negated ("do not knot",
"without knotting", coordinated "do not grab or knot"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
knot bin", "my red knot bin", "the freshly knotted red block") --
and passive descriptions ("the red block that was knotted", "was freshly
knotted") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Knot the rope and wave hello.', 'Knotting the rope, grab the red block.', 'Grab the red block, then knot the rope.', 'He knots the rope, wave hello.', 'Never wave, knot the rope and grab the red block.', 'Knot the rope, then stand up.'])
def test_knot_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not knot the rope, wave hello.', ['wave()']), ('Without knotting the rope, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never knot the rope, wave hello.', ['wave()']), ('Do not ever knot the rope, wave hello.', ['wave()']), ('Cannot knot the rope, wave hello.', ['wave()']), ("Shouldn't knot the rope, wave hello.", ['wave()']), ('Do not quickly knot the rope, wave hello.', ['wave()']), ('Grab the red block near the knot bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red knot bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly knotted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new knot bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red knot bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was knotted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly knotted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or knot the rope, stand up.', ['stand_up()']), ('Grab the red block that gets knotted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or knot the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_knot():
    assert _plan('Stop knotting the rope.') == ['stop()']
