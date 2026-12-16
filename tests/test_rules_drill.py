"""A drill instruction must not plan the rest and report success.

No whitelist skill can drill, so planning the rest of the instruction
would seal a successful episode for drilling that never happened. The
planner must return no plan instead, while negated ("do not drill",
"without drilling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Drill the hole and wave hello.',
    'Drilling the hole, grab the red block.',
    'Grab the red block, then drill the hole.',
    'He drills the hole, wave hello.',
    'Never wave, drill the hole and grab the red block.',
    'Drill the hole, then stand up.',
])
def test_drill_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not drill the hole, wave hello.', ['wave()']),
    ('Without drilling the hole, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never drill the hole, wave hello.', ['wave()']),
    ('Do not ever drill the hole, wave hello.', ['wave()']),
    ('Cannot drill the hole, wave hello.', ['wave()']),
    ("Shouldn't drill the hole, wave hello.", ['wave()']),
    ('Do not quickly drill the hole, wave hello.', ['wave()']),
    ('Grab the red block next to a drill.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello after a fire drill.', ['wave()']),
    ('Wave hello near power drill.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_drill():
    assert _plan('Stop drilling the hole.') == ["stop()"]
