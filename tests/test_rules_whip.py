"""Whip instruction must not plan the rest and report success.

No whitelist skill can whip, so planning the rest of the instruction
would seal a successful episode for whipping that never happened. The
planner must return no plan instead, while negated ("do not whip",
"without whipping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Whip the cream and wave hello.', 'Whipping the cream, grab the red block.', 'Grab the red block, then whip the cream.', 'He whips the cream, wave hello.', 'Never wave, whip the cream and grab the red block.', 'Whip the cream, then stand up.'])
def test_whip_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not whip the cream, wave hello.', ['wave()']), ('Without whipping the cream, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never whip the cream, wave hello.', ['wave()']), ('Do not ever whip the cream, wave hello.', ['wave()']), ('Cannot whip the cream, wave hello.', ['wave()']), ("Shouldn't whip the cream, wave hello.", ['wave()']), ('Do not quickly whip the cream, wave hello.', ['wave()']), ('Grab the red block near the whip.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the riding whip, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_whip():
    assert _plan('Stop whipping the cream.') == ["stop()"]
