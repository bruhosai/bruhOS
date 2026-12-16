"""Anneal instruction must not plan the rest and report success.

No whitelist skill can anneal, so planning the rest of the instruction
would seal a successful episode for annealing that never happened. The
planner must return no plan instead, while negated ("do not anneal",
"without annealing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Anneal the steel and wave hello.', 'Annealing the steel, grab the red block.', 'Grab the red block, then anneal the steel.', 'He anneals the steel, wave hello.', 'Never wave, anneal the steel and grab the red block.', 'Anneal the steel, then stand up.'])
def test_anneal_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not anneal the steel, wave hello.', ['wave()']), ('Without annealing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never anneal the steel, wave hello.', ['wave()']), ('Do not ever anneal the steel, wave hello.', ['wave()']), ('Cannot anneal the steel, wave hello.', ['wave()']), ("Shouldn't anneal the steel, wave hello.", ['wave()']), ('Do not quickly anneal the steel, wave hello.', ['wave()']), ('Grab this annealed red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_anneal():
    assert _plan('Stop annealing the steel.') == ["stop()"]
