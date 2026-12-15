"""Tuck instruction must not plan the rest and report success.

No whitelist skill can tuck, so planning the rest of the instruction
would seal a successful episode for tucking that never happened. The
planner must return no plan instead, while negated ("do not tuck",
"without tucking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tuck the fabric edge and wave hello.', 'Tucking the fabric edge, grab the red block.', 'Grab the red block, then tuck the fabric edge.', 'He tucks the fabric edge, wave hello.', 'Never wave, tuck the fabric edge and grab the red block.', 'Tuck the fabric edge, then stand up.', 'After you tucked the fabric edge, wave hello.'])
def test_tuck_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tuck the fabric edge, wave hello.', ['wave()']), ('Without tucking the fabric edge, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tuck the fabric edge, wave hello.', ['wave()']), ('Do not ever tuck the fabric edge, wave hello.', ['wave()']), ('Cannot tuck the fabric edge, wave hello.', ['wave()']), ("Shouldn't tuck the fabric edge, wave hello.", ['wave()']), ('Do not quickly tuck the fabric edge, wave hello.', ['wave()']), ('Grab the tucked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the tucked seam.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tuck():
    assert _plan("Stop tucking the fabric edge.") == ["stop()"]
