"""Tighten instruction must not plan the rest and report success.

No whitelist skill can tighten, so planning the rest of the instruction
would seal a successful episode for tightening that never happened. The
planner must return no plan instead, while negated ("do not tighten",
"without tightening", coordinated "do not grab or tighten"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
tighten bin", "my red tighten bin", "the freshly tightened red block") --
and passive descriptions ("the red block that was tightened", "was freshly
tightened") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tighten the bolt and wave hello.', 'Tightening the bolt, grab the red block.', 'Grab the red block, then tighten the bolt.', 'He tightens the bolt, wave hello.', 'Never wave, tighten the bolt and grab the red block.', 'Tighten the bolt, then stand up.'])
def test_tighten_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tighten the bolt, wave hello.', ['wave()']), ('Without tightening the bolt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tighten the bolt, wave hello.', ['wave()']), ('Do not ever tighten the bolt, wave hello.', ['wave()']), ('Cannot tighten the bolt, wave hello.', ['wave()']), ("Shouldn't tighten the bolt, wave hello.", ['wave()']), ('Do not quickly tighten the bolt, wave hello.', ['wave()']), ('Grab the red block near the tighten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red tighten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tightened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new tighten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red tighten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tightened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tightened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or tighten the bolt, stand up.', ['stand_up()']), ('Grab the red block that gets tightened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or tighten the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tighten():
    assert _plan('Stop tightening the bolt.') == ['stop()']
