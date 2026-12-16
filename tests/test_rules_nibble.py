"""Nibble instruction must not plan the rest and report success.

No whitelist skill can nibble, so planning the rest of the instruction
would seal a successful episode for nibbling that never happened. The
planner must return no plan instead, while negated ("do not nibble",
"without nibbling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Nibble the cheese and wave hello.', 'Nibbling the cheese, grab the red block.', 'Grab the red block, then nibble the cheese.', 'He nibbles the cheese, wave hello.', 'Never wave, nibble the cheese and grab the red block.', 'Nibble the cheese, then stand up.'])
def test_nibble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not nibble the cheese, wave hello.', ['wave()']), ('Without nibbling the cheese, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never nibble the cheese, wave hello.', ['wave()']), ('Do not ever nibble the cheese, wave hello.', ['wave()']), ('Cannot nibble the cheese, wave hello.', ['wave()']), ("Shouldn't nibble the cheese, wave hello.", ['wave()']), ('Do not quickly nibble the cheese, wave hello.', ['wave()']), ('Grab the red block near the nibble bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_nibble():
    assert _plan('Stop nibbling the cheese.') == ["stop()"]
