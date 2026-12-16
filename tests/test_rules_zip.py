"""A zip instruction must not plan the rest and report success.

No whitelist skill can zip, so planning the rest of the instruction
would seal a successful episode for zipping that never happened. The
planner must return no plan instead, while negated ("do not zip",
"without zipping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Zip your jacket and wave hello.',
    'Zipping your jacket, grab the red block.',
    'Grab the red block, then zip your jacket.',
    'He zips your jacket, wave hello.',
    'Never wave, zip your jacket and grab the red block.',
    'Zip your jacket, then stand up.',
    'Unzip the bag and wave hello.',
])
def test_zip_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not zip your jacket, wave hello.', ['wave()']),
    ('Without zipping your jacket, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never zip your jacket, wave hello.', ['wave()']),
    ('Do not ever zip your jacket, wave hello.', ['wave()']),
    ('Cannot zip your jacket, wave hello.', ['wave()']),
    ("Shouldn't zip your jacket, wave hello.", ['wave()']),
    ('Do not quickly zip your jacket, wave hello.', ['wave()']),
    ('Grab the red block next to the zip.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello and read the zip code.', ['wave()']),
    ('Grab the red block next to the blue zip.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_zip():
    assert _plan('Stop zipping your jacket.') == ["stop()"]
