"""A mix instruction must not plan the rest and report success.

No whitelist skill can mix, so planning the rest of the instruction
would seal a successful episode for mixing that never happened. The
planner must return no plan instead, while negated ("do not mix",
"without mixing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Mix the batter and wave hello.',
    'Mixing the batter, grab the red block.',
    'Grab the red block, then mix the batter.',
    'He mixes the batter, wave hello.',
    'Never wave, mix the batter and grab the red block.',
    'Mix the batter, then stand up.',
])
def test_mix_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not mix the batter, wave hello.', ['wave()']),
    ('Without mixing the batter, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never mix the batter, wave hello.', ['wave()']),
    ('Do not ever mix the batter, wave hello.', ['wave()']),
    ('Cannot mix the batter, wave hello.', ['wave()']),
    ("Shouldn't mix the batter, wave hello.", ['wave()']),
    ('Do not quickly mix the batter, wave hello.', ['wave()']),
    ('Grab the red block next to the trail mix.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the mix.', ['wave()']),
    ('Wave hello near cake mix.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mix():
    assert _plan('Stop mixing the batter.') == ["stop()"]
