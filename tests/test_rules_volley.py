"""Volley instruction must not plan the rest and report success.

No whitelist skill can volley, so planning the rest of the instruction
would seal a successful episode for volleying that never happened. The
planner must return no plan instead, while negated ("do not volley",
"without volleying", coordinated "do not grab or volley"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
volley bin", "my red volley bin", "the freshly volleyed red block") --
and passive descriptions ("the red block that was volleyed", "was freshly
volleyed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Volley the basketball and wave hello.', 'Volleying the basketball, grab the red block.', 'Grab the red block, then volley the basketball.', 'He volleys the basketball, wave hello.', 'Never wave, volley the basketball and grab the red block.', 'Volley the basketball, then stand up.'])
def test_volley_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not volley the basketball, wave hello.', ['wave()']), ('Without volleying the basketball, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never volley the basketball, wave hello.', ['wave()']), ('Do not ever volley the basketball, wave hello.', ['wave()']), ('Cannot volley the basketball, wave hello.', ['wave()']), ("Shouldn't volley the basketball, wave hello.", ['wave()']), ('Do not quickly volley the basketball, wave hello.', ['wave()']), ('Grab the red block near the volley bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red volley bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly volleyed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new volley bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red volley bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was volleyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly volleyed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or volley the basketball, stand up.', ['stand_up()']), ('Grab the red block that gets volleyed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or volley the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_volley():
    assert _plan('Stop volleying the basketball.') == ['stop()']
