"""Choreograph instruction must not plan the rest and report success.

No whitelist skill can choreograph, so planning the rest of the instruction
would seal a successful episode for choreographing that never happened. The
planner must return no plan instead, while negated ("do not choreograph",
"without choreographing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Choreograph the dance and wave hello.', 'Choreographing the dance, grab the red block.', 'Grab the red block, then choreograph the dance.', 'He choreographs the dance, wave hello.', 'Never wave, choreograph the dance and grab the red block.', 'Choreograph the dance, then stand up.', 'After you choreographed the dance, wave hello.'])
def test_choreograph_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not choreograph the dance, wave hello.', ['wave()']), ('Without choreographing the dance, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never choreograph the dance, wave hello.', ['wave()']), ('Do not ever choreograph the dance, wave hello.', ['wave()']), ('Cannot choreograph the dance, wave hello.', ['wave()']), ("Shouldn't choreograph the dance, wave hello.", ['wave()']), ('Do not quickly choreograph the dance, wave hello.', ['wave()']), ('Grab the choreographed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the choreograph.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_choreograph():
    assert _plan("Stop choreographing the dance.") == ["stop()"]
