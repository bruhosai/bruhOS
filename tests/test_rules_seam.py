"""Seam instruction must not plan the rest and report success.

No whitelist skill can seam, so planning the rest of the instruction
would seal a successful episode for seaming that never happened. The
planner must return no plan instead, while negated ("do not seam",
"without seaming") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Seam the fabric and wave hello.', 'Seaming the fabric, grab the red block.', 'Grab the red block, then seam the fabric.', 'He seams the fabric, wave hello.', 'Never wave, seam the fabric and grab the red block.', 'Seam the fabric, then stand up.', 'After you seamed the fabric, wave hello.'])
def test_seam_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not seam the fabric, wave hello.', ['wave()']), ('Without seaming the fabric, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never seam the fabric, wave hello.', ['wave()']), ('Do not ever seam the fabric, wave hello.', ['wave()']), ('Cannot seam the fabric, wave hello.', ['wave()']), ("Shouldn't seam the fabric, wave hello.", ['wave()']), ('Do not quickly seam the fabric, wave hello.', ['wave()']), ('Grab the seamed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the seamed fabric.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_seam():
    assert _plan("Stop seaming the fabric.") == ["stop()"]
