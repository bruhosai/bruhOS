"""Rebound instruction must not plan the rest and report success.

No whitelist skill can rebound, so planning the rest of the instruction
would seal a successful episode for rebounding that never happened. The
planner must return no plan instead, while negated ("do not rebound",
"without rebounding", coordinated "do not grab or rebound"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
rebound bin", "my red rebound bin", "the freshly rebounded red block") --
and passive descriptions ("the red block that was rebounded", "was freshly
rebounded") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rebound the basketball and wave hello.', 'Rebounding the basketball, grab the red block.', 'Grab the red block, then rebound the basketball.', 'He rebounds the basketball, wave hello.', 'Never wave, rebound the basketball and grab the red block.', 'Rebound the basketball, then stand up.'])
def test_rebound_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rebound the basketball, wave hello.', ['wave()']), ('Without rebounding the basketball, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rebound the basketball, wave hello.', ['wave()']), ('Do not ever rebound the basketball, wave hello.', ['wave()']), ('Cannot rebound the basketball, wave hello.', ['wave()']), ("Shouldn't rebound the basketball, wave hello.", ['wave()']), ('Do not quickly rebound the basketball, wave hello.', ['wave()']), ('Grab the red block near the rebound bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rebound bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly rebounded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new rebound bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red rebound bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was rebounded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly rebounded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or rebound the basketball, stand up.', ['stand_up()']), ('Do not grab the big red block or rebound the basketball, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rebound():
    assert _plan('Stop rebounding the basketball.') == ['stop()']
