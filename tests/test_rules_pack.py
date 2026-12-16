"""A pack instruction must not plan the rest and report success.

No whitelist skill can pack, so planning the rest of the instruction
would seal a successful episode for packing that never happened. The
planner must return no plan instead, while negated ("do not pack",
"without packing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Pack the bag and wave hello.',
    'Packing the bag, grab the red block.',
    'Grab the red block, then pack the bag.',
    'He packs the bag, wave hello.',
    'Never wave, pack the bag and grab the red block.',
    'Pack the bag, then stand up.',
])
def test_pack_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not pack the bag, wave hello.', ['wave()']),
    ('Without packing the bag, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never pack the bag, wave hello.', ['wave()']),
    ('Do not ever pack the bag, wave hello.', ['wave()']),
    ('Cannot pack the bag, wave hello.', ['wave()']),
    ("Shouldn't pack the bag, wave hello.", ['wave()']),
    ('Do not quickly pack the bag, wave hello.', ['wave()']),
    ('Grab the red block next to the ice pack.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the pack.', ['wave()']),
    ('Grab the red block next to the packing tape.', ['walk_toward(target=red_block)', 'grab()']),
    ('Grab the red block next to my pack.', ['walk_toward(target=red_block)', 'grab()']),
    ('Grab the red block next to the red pack.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pack():
    assert _plan('Stop packing the bag.') == ["stop()"]
