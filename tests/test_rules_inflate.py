"""A inflate instruction must not plan the rest and report success.

No whitelist skill can inflate, so planning the rest of the instruction
would seal a successful episode for inflating that never happened. The
planner must return no plan instead, while negated ("do not inflate",
"without inflating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Inflate the balloon and wave hello.', 'Inflating the balloon, grab the red block.', 'Grab the red block, then inflate the balloon.', 'He inflates the balloon, wave hello.', 'Never wave, inflate the balloon and grab the red block.', 'Inflate the balloon, then stand up.'])
def test_inflate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not inflate the balloon, wave hello.', ['wave()']), ('Without inflating the balloon, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never inflate the balloon, wave hello.', ['wave()']), ('Do not ever inflate the balloon, wave hello.', ['wave()']), ('Cannot inflate the balloon, wave hello.', ['wave()']), ("Shouldn't inflate the balloon, wave hello.", ['wave()']), ('Do not quickly inflate the balloon, wave hello.', ['wave()']), ('Do not wave or inflate the balloon, grab the red block.', ['wave()']), ('Do not jump or inflate the balloon, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Without waving or inflating the balloon, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_inflate():
    assert _plan('Stop inflating the balloon.') == ["stop()"]
