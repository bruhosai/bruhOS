"""Clamp instruction must not plan the rest and report success.

No whitelist skill can clamp, so planning the rest of the instruction
would seal a successful episode for clamping that never happened. The
planner must return no plan instead, while negated ("do not clamp",
"without clamping", coordinated "do not grab or clamp"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
clamp bin", "my red clamp bin", "the freshly clamped red block") --
and passive descriptions ("the red block that was clamped", "was freshly
clamped") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Clamp the board and wave hello.', 'Clamping the board, grab the red block.', 'Grab the red block, then clamp the board.', 'He clamps the board, wave hello.', 'Never wave, clamp the board and grab the red block.', 'Clamp the board, then stand up.'])
def test_clamp_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not clamp the board, wave hello.', ['wave()']), ('Without clamping the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never clamp the board, wave hello.', ['wave()']), ('Do not ever clamp the board, wave hello.', ['wave()']), ('Cannot clamp the board, wave hello.', ['wave()']), ("Shouldn't clamp the board, wave hello.", ['wave()']), ('Do not quickly clamp the board, wave hello.', ['wave()']), ('Grab the red block near the clamp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red clamp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly clamped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new clamp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red clamp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was clamped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly clamped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or clamp the board, stand up.', ['stand_up()']), ('Grab the red block that gets clamped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or clamp the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_clamp():
    assert _plan('Stop clamping the board.') == ['stop()']
