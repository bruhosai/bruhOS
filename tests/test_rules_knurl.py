"""Knurl instruction must not plan the rest and report success.

No whitelist skill can knurl, so planning the rest of the instruction
would seal a successful episode for knurling that never happened. The
planner must return no plan instead, while negated ("do not knurl",
"without knurling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Knurl the handle and wave hello.', 'Knurling the handle, grab the red block.', 'Grab the red block, then knurl the handle.', 'He knurls the handle, wave hello.', 'Never wave, knurl the handle and grab the red block.', 'Knurl the handle, then stand up.', 'After you knurled the handle, wave hello.'])
def test_knurl_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not knurl the handle, wave hello.', ['wave()']), ('Without knurling the handle, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never knurl the handle, wave hello.', ['wave()']), ('Do not ever knurl the handle, wave hello.', ['wave()']), ('Cannot knurl the handle, wave hello.', ['wave()']), ("Shouldn't knurl the handle, wave hello.", ['wave()']), ('Do not quickly knurl the handle, wave hello.', ['wave()']), ('Grab the knurled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the knurl.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_knurl():
    assert _plan("Stop knurling the handle.") == ["stop()"]
