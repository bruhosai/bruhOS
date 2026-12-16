"""Laminate instruction must not plan the rest and report success.

No whitelist skill can laminate, so planning the rest of the instruction
would seal a successful episode for laminating that never happened. The
planner must return no plan instead, while negated ("do not laminate",
"without laminating", coordinated "do not grab or laminate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
laminate bin", "my red laminate bin", "the freshly laminated red block") --
and passive descriptions ("the red block that was laminated", "was freshly
laminated") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Laminate the countertop and wave hello.', 'Laminating the countertop, grab the red block.', 'Grab the red block, then laminate the countertop.', 'He laminates the countertop, wave hello.', 'Never wave, laminate the countertop and grab the red block.', 'Laminate the countertop, then stand up.'])
def test_laminate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not laminate the countertop, wave hello.', ['wave()']), ('Without laminating the countertop, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never laminate the countertop, wave hello.', ['wave()']), ('Do not ever laminate the countertop, wave hello.', ['wave()']), ('Cannot laminate the countertop, wave hello.', ['wave()']), ("Shouldn't laminate the countertop, wave hello.", ['wave()']), ('Do not quickly laminate the countertop, wave hello.', ['wave()']), ('Grab the red block near the laminate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red laminate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly laminated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new laminate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red laminate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was laminated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly laminated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or laminate the countertop, stand up.', ['stand_up()']), ('Do not grab the big red block or laminate the countertop, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_laminate():
    assert _plan('Stop laminating the countertop.') == ['stop()']


def test_laminate_not_only_is_an_instruction():
    assert _plan('Not only Laminate the cabinet, also wave hello.') == []


def test_laminate_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new laminate bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now laminated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets laminated.') == ['walk_toward(target=red_block)', 'grab()']
