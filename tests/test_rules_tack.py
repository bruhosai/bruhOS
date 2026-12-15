"""Tack instruction must not plan the rest and report success.

No whitelist skill can tack, so planning the rest of the instruction
would seal a successful episode for tacking that never happened. The
planner must return no plan instead, while negated ("do not tack",
"without tacking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tack the seam and wave hello.', 'Tacking the seam, grab the red block.', 'Grab the red block, then tack the seam.', 'He tacks the seam, wave hello.', 'Never wave, tack the seam and grab the red block.', 'Tack the seam, then stand up.', 'After you tacked the seam, wave hello.'])
def test_tack_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tack the seam, wave hello.', ['wave()']), ('Without tacking the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tack the seam, wave hello.', ['wave()']), ('Do not ever tack the seam, wave hello.', ['wave()']), ('Cannot tack the seam, wave hello.', ['wave()']), ("Shouldn't tack the seam, wave hello.", ['wave()']), ('Do not quickly tack the seam, wave hello.', ['wave()']), ('Grab the tacked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the tacked seam.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tack():
    assert _plan("Stop tacking the seam.") == ["stop()"]
