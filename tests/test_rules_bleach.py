"""Bleach instruction must not plan the rest and report success.

No whitelist skill can bleach, so planning the rest of the instruction
would seal a successful episode for bleaching that never happened. The
planner must return no plan instead, while negated ("do not bleach",
"without bleaching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bleach the towel and wave hello.', 'Bleaching the towel, grab the red block.', 'Grab the red block, then bleach the towel.', 'He bleaches the towel, wave hello.', 'Never wave, bleach the towel and grab the red block.', 'Bleach the towel, then stand up.'])
def test_bleach_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bleach the towel, wave hello.', ['wave()']), ('Without bleaching the towel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bleach the towel, wave hello.', ['wave()']), ('Do not ever bleach the towel, wave hello.', ['wave()']), ('Cannot bleach the towel, wave hello.', ['wave()']), ("Shouldn't bleach the towel, wave hello.", ['wave()']), ('Do not quickly bleach the towel, wave hello.', ['wave()']), ('Grab the red block near the bleach.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the bottle of bleach, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bleach():
    assert _plan('Stop bleaching the towel.') == ["stop()"]
