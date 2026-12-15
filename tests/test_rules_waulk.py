"""Waulk instruction must not plan the rest and report success.

No whitelist skill can waulk, so planning the rest of the instruction
would seal a successful episode for waulking that never happened. The
planner must return no plan instead, while negated ("do not waulk",
"without waulking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Waulk the tweed and wave hello.', 'Waulking the tweed, grab the red block.', 'Grab the red block, then waulk the tweed.', 'He waulks the tweed, wave hello.', 'Never wave, waulk the tweed and grab the red block.', 'Waulk the tweed, then stand up.', 'After you waulked the tweed, wave hello.'])
def test_waulk_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not waulk the tweed, wave hello.', ['wave()']), ('Without waulking the tweed, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never waulk the tweed, wave hello.', ['wave()']), ('Do not ever waulk the tweed, wave hello.', ['wave()']), ('Cannot waulk the tweed, wave hello.', ['wave()']), ("Shouldn't waulk the tweed, wave hello.", ['wave()']), ('Do not quickly waulk the tweed, wave hello.', ['wave()']), ('Grab the waulked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the waulked tweed.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_waulk():
    assert _plan("Stop waulking the tweed.") == ["stop()"]
