"""Squirt instruction must not plan the rest and report success.

No whitelist skill can squirt, so planning the rest of the instruction
would seal a successful episode for squirting that never happened. The
planner must return no plan instead, while negated ("do not squirt",
"without squirting", coordinated "do not grab or squirt"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
squirt bin", "my red squirt bin", "the freshly squirted red block") --
and passive descriptions ("the red block that was squirted", "was freshly
squirted") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Squirt the water and wave hello.', 'Squirting the water, grab the red block.', 'Grab the red block, then squirt the water.', 'He squirts the water, wave hello.', 'Never wave, squirt the water and grab the red block.', 'Squirt the water, then stand up.'])
def test_squirt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not squirt the water, wave hello.', ['wave()']), ('Without squirting the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never squirt the water, wave hello.', ['wave()']), ('Do not ever squirt the water, wave hello.', ['wave()']), ('Cannot squirt the water, wave hello.', ['wave()']), ("Shouldn't squirt the water, wave hello.", ['wave()']), ('Do not quickly squirt the water, wave hello.', ['wave()']), ('Grab the red block near the squirt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red squirt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly squirted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new squirt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red squirt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was squirted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly squirted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or squirt the water, stand up.', ['stand_up()']), ('Grab the red block that gets squirted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or squirt the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_squirt():
    assert _plan('Stop squirting the water.') == ['stop()']
