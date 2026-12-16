"""A comb instruction must not plan the rest and report success.

No whitelist skill can comb, so planning the rest of the instruction
would seal a successful episode for combing that never happened. The
planner must return no plan instead, while negated ("do not comb",
"without combing") and noun ("the comb") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Comb the hair and wave hello.',
    'Combing the hair, grab the red block.',
    'Grab the red block, then comb the hair.',
    'He combs the hair, wave hello.',
    'Never wave, comb the hair and grab the red block.',
    'Comb the hair, then stand up.',
])
def test_comb_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not comb the hair, wave hello.', ['wave()']),
    ('Without combing the hair, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never comb the hair, wave hello.', ['wave()']),
    ('Do not ever comb the hair, wave hello.', ['wave()']),
    ('Cannot comb the hair, wave hello.', ['wave()']),
    ("Shouldn't comb the dog, wave hello.", ['wave()']),
    ('Do not quickly comb the dog, wave hello.', ['wave()']),
    ('Wave hello by the honey comb.', ['wave()']),
    ('Grab the red block next to the comb.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_comb():
    assert _plan("Stop combing the hair.") == ["stop()"]
