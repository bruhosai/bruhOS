"""Refine instruction must not plan the rest and report success.

No whitelist skill can refine, so planning the rest of the instruction
would seal a successful episode for refining that never happened. The
planner must return no plan instead, while negated ("do not refine",
"without refining", coordinated "do not grab or refine"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
refine bin", "my red refine bin", "the freshly refined red block") --
and passive descriptions ("the red block that was refined", "was freshly
refined") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Refine the oil and wave hello.', 'Refining the oil, grab the red block.', 'Grab the red block, then refine the oil.', 'He refines the oil, wave hello.', 'Never wave, refine the oil and grab the red block.', 'Refine the oil, then stand up.'])
def test_refine_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not refine the oil, wave hello.', ['wave()']), ('Without refining the oil, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never refine the oil, wave hello.', ['wave()']), ('Do not ever refine the oil, wave hello.', ['wave()']), ('Cannot refine the oil, wave hello.', ['wave()']), ("Shouldn't refine the oil, wave hello.", ['wave()']), ('Do not quickly refine the oil, wave hello.', ['wave()']), ('Grab the red block near the refine bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red refine bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly refined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new refine bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red refine bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was refined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly refined.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or refine the oil, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_refine():
    assert _plan('Stop refining the oil.') == ['stop()']


def test_refine_not_only_is_an_instruction():
    assert _plan('Not only Refine the cabinet, also wave hello.') == []


def test_refine_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new refine bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now refined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets refined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Do not grab the big red block or refine the thing, stand up.') == ['stand_up()']
