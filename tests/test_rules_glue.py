"""A glue instruction must not plan the rest and report success.

No whitelist skill can glue, so planning the rest of the instruction
would seal a successful episode for gluing that never happened. The
planner must return no plan instead, while negated ("do not glue",
"without gluing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Glue the paper and wave hello.',
    'Gluing the paper, grab the red block.',
    'Grab the red block, then glue the paper.',
    'He glues the paper, wave hello.',
    'Never wave, glue the paper and grab the red block.',
    'Glue the paper, then stand up.',
])
def test_glue_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not glue the paper, wave hello.', ['wave()']),
    ('Without gluing the paper, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never glue the paper, wave hello.', ['wave()']),
    ('Do not ever glue the paper, wave hello.', ['wave()']),
    ('Cannot glue the paper, wave hello.', ['wave()']),
    ("Shouldn't glue the paper, wave hello.", ['wave()']),
    ('Do not quickly glue the paper, wave hello.', ['wave()']),
    ('Grab the red block next to the glue.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to a glue stick.', ['wave()']),
    ('Wave hello near hot glue.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_glue():
    assert _plan('Stop gluing the paper.') == ["stop()"]
