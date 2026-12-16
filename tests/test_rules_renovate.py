"""Renovate instruction must not plan the rest and report success.

No whitelist skill can renovate, so planning the rest of the instruction
would seal a successful episode for renovating that never happened. The
planner must return no plan instead, while negated ("do not renovate",
"without renovating", coordinated "do not grab or renovate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
renovate bin", "my red renovate bin", "the freshly renovated red block") --
and passive descriptions ("the red block that was renovated", "was freshly
renovated") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Renovate the kitchen and wave hello.', 'Renovating the kitchen, grab the red block.', 'Grab the red block, then renovate the kitchen.', 'He renovates the kitchen, wave hello.', 'Never wave, renovate the kitchen and grab the red block.', 'Renovate the kitchen, then stand up.'])
def test_renovate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not renovate the kitchen, wave hello.', ['wave()']), ('Without renovating the kitchen, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never renovate the kitchen, wave hello.', ['wave()']), ('Do not ever renovate the kitchen, wave hello.', ['wave()']), ('Cannot renovate the kitchen, wave hello.', ['wave()']), ("Shouldn't renovate the kitchen, wave hello.", ['wave()']), ('Do not quickly renovate the kitchen, wave hello.', ['wave()']), ('Grab the red block near the renovate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red renovate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly renovated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new renovate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red renovate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was renovated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly renovated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or renovate the kitchen, stand up.', ['stand_up()']), ('Grab the red block that gets renovated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or renovate the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_renovate():
    assert _plan('Stop renovating the kitchen.') == ['stop()']
