"""A talk instruction must not plan the rest and report success.

No whitelist skill can talk, so planning the rest of the instruction
would seal a successful episode for talking that never happened. The
planner must return no plan instead, while negated ("do not talk",
"without talking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Talk to me and wave hello.',
    'Talking to me, grab the red block.',
    'Grab the red block, then talk to me.',
    'He talks to me, wave hello.',
    'Never wave, talk to me and grab the red block.',
    'Talk to me, then stand up.',
])
def test_talk_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not talk to me, wave hello.', ['wave()']),
    ('Without talking to me, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never talk to me, wave hello.', ['wave()']),
    ('Do not ever talk to me, wave hello.', ['wave()']),
    ('Cannot talk to me, wave hello.', ['wave()']),
    ("Shouldn't talk to me, wave hello.", ['wave()']),
    ('Do not quickly talk to me, wave hello.', ['wave()']),
    ('Wave hello after the talk.', ['wave()']),
    ('Wave hello during the talk show.', ['wave()']),
    ('Grab the red block next to the talking toy.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello, we talked earlier.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_talk():
    assert _plan('Stop talking to me.') == ["stop()"]
