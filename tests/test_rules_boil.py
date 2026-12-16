"""A boil instruction must not plan the rest and report success.

No whitelist skill can boil, so planning the rest of the instruction
would seal a successful episode for boiling that never happened. The
planner must return no plan instead, while negated ("do not boil",
"without boiling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Boil the water and wave hello.',
    'Boiling the water, grab the red block.',
    'Grab the red block, then boil the water.',
    'He boils the water, wave hello.',
    'Never wave, boil the water and grab the red block.',
    'Boil the water, then stand up.',
])
def test_boil_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not boil the water, wave hello.', ['wave()']),
    ('Without boiling the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never boil the water, wave hello.', ['wave()']),
    ('Do not ever boil the water, wave hello.', ['wave()']),
    ('Cannot boil the water, wave hello.', ['wave()']),
    ("Shouldn't boil the water, wave hello.", ['wave()']),
    ('Do not quickly boil the water, wave hello.', ['wave()']),
    ('Wave hello, bring the water to a boil.', ['wave()']),
    ('Grab the red block by the pot at a boil.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello near boiling pot.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_boil():
    assert _plan('Stop boiling the water.') == ["stop()"]
