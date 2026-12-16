"""A chop instruction must not plan the rest and report success.

No whitelist skill can chop, so planning the rest of the instruction
would seal a successful episode for chopping that never happened. The
planner must return no plan instead, while negated ("do not chop",
"without chopping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Chop the onions and wave hello.',
    'Chopping the onions, grab the red block.',
    'Grab the red block, then chop the onions.',
    'He chops the onions, wave hello.',
    'Never wave, chop the onions and grab the red block.',
    'Chop the onions, then stand up.',
])
def test_chop_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not chop the onions, wave hello.', ['wave()']),
    ('Without chopping the onions, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never chop the onions, wave hello.', ['wave()']),
    ('Do not ever chop the onions, wave hello.', ['wave()']),
    ('Cannot chop the onions, wave hello.', ['wave()']),
    ("Shouldn't chop the onions, wave hello.", ['wave()']),
    ('Do not quickly chop the onions, wave hello.', ['wave()']),
    ('Grab the red block next to a pork chop.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello after a karate chop.', ['wave()']),
    ('Wave hello near the lamb chop.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chop():
    assert _plan('Stop chopping the onions.') == ["stop()"]
