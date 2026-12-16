"""Burl instruction must not plan the rest and report success.

No whitelist skill can burl, so planning the rest of the instruction
would seal a successful episode for burling that never happened. The
planner must return no plan instead, while negated ("do not burl",
"without burling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Burl the fabric and wave hello.', 'Burling the fabric, grab the red block.', 'Grab the red block, then burl the fabric.', 'He burls the fabric, wave hello.', 'Never wave, burl the fabric and grab the red block.', 'Burl the fabric, then stand up.', 'After you burled the fabric, wave hello.'])
def test_burl_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not burl the fabric, wave hello.', ['wave()']), ('Without burling the fabric, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never burl the fabric, wave hello.', ['wave()']), ('Do not ever burl the fabric, wave hello.', ['wave()']), ('Cannot burl the fabric, wave hello.', ['wave()']), ("Shouldn't burl the fabric, wave hello.", ['wave()']), ('Do not quickly burl the fabric, wave hello.', ['wave()']), ('Grab the burled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the burled fabric.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_burl():
    assert _plan("Stop burling the fabric.") == ["stop()"]
