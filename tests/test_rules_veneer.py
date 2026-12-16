"""Veneer instruction must not plan the rest and report success.

No whitelist skill can veneer, so planning the rest of the instruction
would seal a successful episode for veneering that never happened. The
planner must return no plan instead, while negated ("do not veneer",
"without veneering", coordinated "do not grab or veneer"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
veneer bin", "my red veneer bin", "the freshly veneered red block") --
and passive descriptions ("the red block that was veneered", "was freshly
veneered") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Veneer the cabinet and wave hello.', 'Veneering the cabinet, grab the red block.', 'Grab the red block, then veneer the cabinet.', 'He veneers the cabinet, wave hello.', 'Never wave, veneer the cabinet and grab the red block.', 'Veneer the cabinet, then stand up.'])
def test_veneer_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not veneer the cabinet, wave hello.', ['wave()']), ('Without veneering the cabinet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never veneer the cabinet, wave hello.', ['wave()']), ('Do not ever veneer the cabinet, wave hello.', ['wave()']), ('Cannot veneer the cabinet, wave hello.', ['wave()']), ("Shouldn't veneer the cabinet, wave hello.", ['wave()']), ('Do not quickly veneer the cabinet, wave hello.', ['wave()']), ('Grab the red block near the veneer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red veneer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly veneered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new veneer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red veneer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was veneered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly veneered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or veneer the cabinet, stand up.', ['stand_up()']), ('Do not grab the big red block or veneer the cabinet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_veneer():
    assert _plan('Stop veneering the cabinet.') == ['stop()']


def test_veneer_not_only_is_an_instruction():
    assert _plan('Not only Veneer the cabinet, also wave hello.') == []


def test_veneer_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new veneer bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now veneered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets veneered.') == ['walk_toward(target=red_block)', 'grab()']
