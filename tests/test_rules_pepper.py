"""Pepper instruction must not plan the rest and report success.

No whitelist skill can pepper, so planning the rest of the instruction
would seal a successful episode for peppering that never happened. The
planner must return no plan instead, while negated ("do not pepper",
"without peppering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pepper the steak and wave hello.', 'Peppering the steak, grab the red block.', 'Grab the red block, then pepper the steak.', 'He peppers the steak, wave hello.', 'Never wave, pepper the steak and grab the red block.', 'Pepper the steak, then stand up.'])
def test_pepper_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pepper the steak, wave hello.', ['wave()']), ('Without peppering the steak, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pepper the steak, wave hello.', ['wave()']), ('Do not ever pepper the steak, wave hello.', ['wave()']), ('Cannot pepper the steak, wave hello.', ['wave()']), ("Shouldn't pepper the steak, wave hello.", ['wave()']), ('Do not quickly pepper the steak, wave hello.', ['wave()']), ('Grab the red block near the pepper.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the bell pepper, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pepper():
    assert _plan('Stop peppering the steak.') == ["stop()"]
