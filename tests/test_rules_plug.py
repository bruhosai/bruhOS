"""A plug instruction must not plan the rest and report success.

No whitelist skill can plug, so planning the rest of the instruction
would seal a successful episode for plugging that never happened. The
planner must return no plan instead, while negated ("do not plug",
"without plugging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Plug in the lamp and wave hello.',
    'Plugging in the lamp, grab the red block.',
    'Grab the red block, then plug in the lamp.',
    'He plugs in the lamp, wave hello.',
    'Never wave, plug in the lamp and grab the red block.',
    'Plug in the lamp, then stand up.',
])
def test_plug_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not plug in the lamp, wave hello.', ['wave()']),
    ('Without plugging in the lamp, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never plug in the lamp, wave hello.', ['wave()']),
    ('Do not ever plug in the lamp, wave hello.', ['wave()']),
    ('Cannot plug in the lamp, wave hello.', ['wave()']),
    ("Shouldn't plug in the lamp, wave hello.", ['wave()']),
    ('Do not quickly plug in the lamp, wave hello.', ['wave()']),
    ('Grab the red block next to a plug.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the plug.', ['wave()']),
    ('Wave hello near spark plug.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_plug():
    assert _plan('Stop plugging in the lamp.') == ["stop()"]
