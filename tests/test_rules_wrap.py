"""A wrap instruction must not plan the rest and report success.

No whitelist skill can wrap, so planning the rest of the instruction
would seal a successful episode for wrapping that never happened. The
planner must return no plan instead, while negated ("do not wrap",
"without wrapping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Wrap the gift and wave hello.',
    'Wrapping the gift, grab the red block.',
    'Grab the red block, then wrap the gift.',
    'He wraps the gift, wave hello.',
    'Never wave, wrap the gift and grab the red block.',
    'Wrap the gift, then stand up.',
])
def test_wrap_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not wrap the gift, wave hello.', ['wave()']),
    ('Without wrapping the gift, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never wrap the gift, wave hello.', ['wave()']),
    ('Do not ever wrap the gift, wave hello.', ['wave()']),
    ('Cannot wrap the gift, wave hello.', ['wave()']),
    ("Shouldn't wrap the gift, wave hello.", ['wave()']),
    ('Do not quickly wrap the gift, wave hello.', ['wave()']),
    ('Grab the red block next to the bubble wrap.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello after a wrap.', ['wave()']),
    ('Grab the red block next to the wrapping paper.', ['walk_toward(target=red_block)', 'grab()']),
    ('Grab the red block next to the gift wrap.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_wrap():
    assert _plan('Stop wrapping the gift.') == ["stop()"]
