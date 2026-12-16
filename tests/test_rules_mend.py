"""A mend instruction must not plan the rest and report success.

No whitelist skill can mend, so planning the rest of the instruction
would seal a successful episode for mending that never happened. The
planner must return no plan instead, while negated ("do not mend",
"without mending") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Mend the shirt and wave hello.',
    'Mending the shirt, grab the red block.',
    'Grab the red block, then mend the shirt.',
    'He mends the shirt, wave hello.',
    'Never wave, mend the shirt and grab the red block.',
    'Mend the shirt, then stand up.',
])
def test_mend_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not mend the shirt, wave hello.', ['wave()']),
    ('Without mending the shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never mend the shirt, wave hello.', ['wave()']),
    ('Do not ever mend the shirt, wave hello.', ['wave()']),
    ('Cannot mend the shirt, wave hello.', ['wave()']),
    ("Shouldn't mend the shirt, wave hello.", ['wave()']),
    ('Do not quickly mend the shirt, wave hello.', ['wave()']),
    ('Wave hello, he is on the mend.', ['wave()']),
    ('Grab the red block next to a mend.', ['walk_toward(target=red_block)', 'grab()']),
    ('Grab the red block next to the mended toy.', ['walk_toward(target=red_block)', 'grab()']),
    ('Grab the red block next to the mending kit.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mend():
    assert _plan('Stop mending the shirt.') == ["stop()"]
