"""A peel instruction must not plan the rest and report success.

No whitelist skill can peel, so planning the rest of the instruction
would seal a successful episode for peeling that never happened. The
planner must return no plan instead, while negated ("do not peel",
"without peeling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Peel the potato and wave hello.',
    'Peeling the potato, grab the red block.',
    'Grab the red block, then peel the potato.',
    'He peels the potato, wave hello.',
    'Never wave, peel the potato and grab the red block.',
    'Peel the potato, then stand up.',
])
def test_peel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not peel the potato, wave hello.', ['wave()']),
    ('Without peeling the potato, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never peel the potato, wave hello.', ['wave()']),
    ('Do not ever peel the potato, wave hello.', ['wave()']),
    ('Cannot peel the potato, wave hello.', ['wave()']),
    ("Shouldn't peel the potato, wave hello.", ['wave()']),
    ('Do not quickly peel the potato, wave hello.', ['wave()']),
    ('Grab the red block next to an orange peel.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the banana peel.', ['wave()']),
    ('Wave hello near the lemon peel.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_peel():
    assert _plan('Stop peeling the potato.') == ["stop()"]
