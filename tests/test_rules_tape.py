"""Tape instruction must not plan the rest and report success.

No whitelist skill can tape, so planning the rest of the instruction
would seal a successful episode for taping that never happened. The
planner must return no plan instead, while negated ("do not tape",
"without taping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tape the poster and wave hello.', 'Taping the poster, grab the red block.', 'Grab the red block, then tape the poster.', 'He tapes the poster, wave hello.', 'Never wave, tape the poster and grab the red block.', 'Tape the poster, then stand up.'])
def test_tape_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tape the poster, wave hello.', ['wave()']), ('Without taping the poster, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tape the poster, wave hello.', ['wave()']), ('Do not ever tape the poster, wave hello.', ['wave()']), ('Cannot tape the poster, wave hello.', ['wave()']), ("Shouldn't tape the poster, wave hello.", ['wave()']), ('Do not quickly tape the poster, wave hello.', ['wave()']), ('Grab the tape red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the duct tape red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tape():
    assert _plan('Stop taping the poster.') == ["stop()"]
