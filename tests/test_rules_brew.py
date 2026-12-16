"""A brew instruction must not plan the rest and report success.

No whitelist skill can brew, so planning the rest of the instruction
would seal a successful episode for brewing that never happened. The
planner must return no plan instead, while negated ("do not brew",
"without brewing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Brew the tea and wave hello.',
    'Brewing the tea, grab the red block.',
    'Grab the red block, then brew the tea.',
    'He brews the tea, wave hello.',
    'Never wave, brew the tea and grab the red block.',
    'Brew the tea, then stand up.',
])
def test_brew_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not brew the tea, wave hello.', ['wave()']),
    ('Without brewing the tea, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never brew the tea, wave hello.', ['wave()']),
    ('Do not ever brew the tea, wave hello.', ['wave()']),
    ('Cannot brew the tea, wave hello.', ['wave()']),
    ("Shouldn't brew the tea, wave hello.", ['wave()']),
    ('Do not quickly brew the tea, wave hello.', ['wave()']),
    ('Grab the red block next to a brew.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the brew.', ['wave()']),
    ('Wave hello near cold brew.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_brew():
    assert _plan('Stop brewing the tea.') == ["stop()"]
