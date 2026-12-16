"""Cream instruction must not plan the rest and report success.

No whitelist skill can cream, so planning the rest of the instruction
would seal a successful episode for creaming that never happened. The
planner must return no plan instead, while negated ("do not cream",
"without creaming") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cream the butter and wave hello.', 'Creaming the butter, grab the red block.', 'Grab the red block, then cream the butter.', 'He creams the butter, wave hello.', 'Never wave, cream the butter and grab the red block.', 'Cream the butter, then stand up.'])
def test_cream_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cream the butter, wave hello.', ['wave()']), ('Without creaming the butter, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cream the butter, wave hello.', ['wave()']), ('Do not ever cream the butter, wave hello.', ['wave()']), ('Cannot cream the butter, wave hello.', ['wave()']), ("Shouldn't cream the butter, wave hello.", ['wave()']), ('Do not quickly cream the butter, wave hello.', ['wave()']), ('Grab the red block near the cream.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the ice cream, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cream():
    assert _plan('Stop creaming the butter.') == ["stop()"]
