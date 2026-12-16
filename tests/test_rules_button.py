"""A button instruction must not plan the rest and report success.

No whitelist skill can button, so planning the rest of the instruction
would seal a successful episode for buttoning that never happened. The
planner must return no plan instead, while negated ("do not button",
"without buttoning") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Button your shirt and wave hello.',
    'Buttoning your shirt, grab the red block.',
    'Grab the red block, then button your shirt.',
    'He buttons your shirt, wave hello.',
    'Never wave, button your shirt and grab the red block.',
    'Button your shirt, then stand up.',
])
def test_button_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not button your shirt, wave hello.', ['wave()']),
    ('Without buttoning your shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never button your shirt, wave hello.', ['wave()']),
    ('Do not ever button your shirt, wave hello.', ['wave()']),
    ('Cannot button your shirt, wave hello.', ['wave()']),
    ("Shouldn't button your shirt, wave hello.", ['wave()']),
    ('Do not quickly button your shirt, wave hello.', ['wave()']),
    ('Grab the red block next to the button.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to a button.', ['wave()']),
    ('Grab the red block next to the red button.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_button():
    assert _plan('Stop buttoning your shirt.') == ["stop()"]
