"""A deflate instruction must not plan the rest and report success.

No whitelist skill can deflate, so planning the rest of the instruction
would seal a successful episode for deflating that never happened. The
planner must return no plan instead, while negated ("do not deflate",
"without deflating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Deflate the balloon and wave hello.', 'Deflating the balloon, grab the red block.', 'Grab the red block, then deflate the balloon.', 'He deflates the balloon, wave hello.', 'Never wave, deflate the balloon and grab the red block.', 'Deflate the balloon, then stand up.'])
def test_deflate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not deflate the balloon, wave hello.', ['wave()']), ('Without deflating the balloon, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never deflate the balloon, wave hello.', ['wave()']), ('Do not ever deflate the balloon, wave hello.', ['wave()']), ('Cannot deflate the balloon, wave hello.', ['wave()']), ("Shouldn't deflate the balloon, wave hello.", ['wave()']), ('Do not quickly deflate the balloon, wave hello.', ['wave()']), ('Do not wave or deflate the balloon, grab the red block.', ['wave()']), ('Do not jump or deflate the balloon, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Without waving or deflating the balloon, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_deflate():
    assert _plan('Stop deflating the balloon.') == ["stop()"]
