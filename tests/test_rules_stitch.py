"""Stitch instruction must not plan the rest and report success.

No whitelist skill can stitch, so planning the rest of the instruction
would seal a successful episode for stitching that never happened. The
planner must return no plan instead, while negated ("do not stitch",
"without stitching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stitch the seam and wave hello.', 'Stitching the seam, grab the red block.', 'Grab the red block, then stitch the seam.', 'He stitches the seam, wave hello.', 'Never wave, stitch the seam and grab the red block.', 'Stitch the seam, then stand up.'])
def test_stitch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stitch the seam, wave hello.', ['wave()']), ('Without stitching the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stitch the seam, wave hello.', ['wave()']), ('Do not ever stitch the seam, wave hello.', ['wave()']), ('Cannot stitch the seam, wave hello.', ['wave()']), ("Shouldn't stitch the seam, wave hello.", ['wave()']), ('Do not quickly stitch the seam, wave hello.', ['wave()']), ('Grab the stitch red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the cross stitch red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stitch():
    assert _plan('Stop stitching the seam.') == ["stop()"]
