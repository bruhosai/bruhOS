"""Shred instruction must not plan the rest and report success.

No whitelist skill can shred, so planning the rest of the instruction
would seal a successful episode for shredding that never happened. The
planner must return no plan instead, while negated ("do not shred",
"without shredding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shred the paper and wave hello.', 'Shredding the paper, grab the red block.', 'Grab the red block, then shred the paper.', 'He shreds the paper, wave hello.', 'Never wave, shred the paper and grab the red block.', 'Shred the paper, then stand up.'])
def test_shred_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shred the paper, wave hello.', ['wave()']), ('Without shredding the paper, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shred the paper, wave hello.', ['wave()']), ('Do not ever shred the paper, wave hello.', ['wave()']), ('Cannot shred the paper, wave hello.', ['wave()']), ("Shouldn't shred the paper, wave hello.", ['wave()']), ('Do not quickly shred the paper, wave hello.', ['wave()']), ('Grab the red block near the shred bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the paper shredding, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shred():
    assert _plan('Stop shredding the paper.') == ["stop()"]
