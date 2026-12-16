"""Poach instruction must not plan the rest and report success.

No whitelist skill can poach, so planning the rest of the instruction
would seal a successful episode for poaching that never happened. The
planner must return no plan instead, while negated ("do not poach",
"without poaching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Poach the egg and wave hello.', 'Poaching the egg, grab the red block.', 'Grab the red block, then poach the egg.', 'He poaches the egg, wave hello.', 'Never wave, poach the egg and grab the red block.', 'Poach the egg, then stand up.'])
def test_poach_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not poach the egg, wave hello.', ['wave()']), ('Without poaching the egg, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never poach the egg, wave hello.', ['wave()']), ('Do not ever poach the egg, wave hello.', ['wave()']), ('Cannot poach the egg, wave hello.', ['wave()']), ("Shouldn't poach the egg, wave hello.", ['wave()']), ('Do not quickly poach the egg, wave hello.', ['wave()']), ('Do not please poach the egg, wave hello.', ['wave()']), ('Grab the poaching liquid, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_poach():
    assert _plan('Stop poaching the egg.') == ["stop()"]
