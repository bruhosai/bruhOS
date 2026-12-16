"""A rinse instruction must not plan the rest and report success.

No whitelist skill can rinse, so planning the rest of the instruction
would seal a successful episode for rinsing that never happened. The
planner must return no plan instead, while negated ("do not rinse",
"without rinsing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Rinse the cup and wave hello.',
    'Rinsing the cup, grab the red block.',
    'Grab the red block, then rinse the cup.',
    'He rinses the cup, wave hello.',
    'Never wave, rinse the cup and grab the red block.',
    'Rinse the cup, then stand up.',
])
def test_rinse_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not rinse the cup, wave hello.', ['wave()']),
    ('Without rinsing the cup, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never rinse the cup, wave hello.', ['wave()']),
    ('Do not ever rinse the cup, wave hello.', ['wave()']),
    ('Cannot rinse the cup, wave hello.', ['wave()']),
    ("Shouldn't rinse the cup, wave hello.", ['wave()']),
    ('Do not quickly rinse the cup, wave hello.', ['wave()']),
    ('Give the cup a rinse and wave hello.', ['wave()']),
    ('Grab the red block after the rinse.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello near the mouth rinse.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rinse():
    assert _plan('Stop rinsing the cup.') == ["stop()"]
