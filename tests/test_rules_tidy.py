"""A tidy instruction must not plan the rest and report success.

No whitelist skill can tidy, so planning the rest of the instruction
would seal a successful episode for tidying that never happened. The
planner must return no plan instead, while negated ("do not tidy",
"without tidying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Tidy the room and wave hello.',
    'Tidying the room, grab the red block.',
    'Grab the red block, then tidy the room.',
    'He tidies the room, wave hello.',
    'Never wave, tidy the room and grab the red block.',
    'Tidy the room, then stand up.',
])
def test_tidy_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not tidy the room, wave hello.', ['wave()']),
    ('Without tidying the room, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never tidy the room, wave hello.', ['wave()']),
    ('Do not ever tidy the room, wave hello.', ['wave()']),
    ('Cannot tidy the room, wave hello.', ['wave()']),
    ("Shouldn't tidy the room, wave hello.", ['wave()']),
    ('Do not quickly tidy the room, wave hello.', ['wave()']),
    ('Grab the red block in a tidy room.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello, the room is tidy.', ['wave()']),
    ('Wave hello, the room was tidied.', ['wave()']),
    ('Wave hello, the room is more tidy.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tidy():
    assert _plan('Stop tidying the room.') == ["stop()"]
