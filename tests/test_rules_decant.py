"""Decant instruction must not plan the rest and report success.

No whitelist skill can decant, so planning the rest of the instruction
would seal a successful episode for decanting that never happened. The
planner must return no plan instead, while negated ("do not decant",
"without decanting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Decant the wine and wave hello.', 'Decanting the wine, grab the red block.', 'Grab the red block, then decant the wine.', 'He decants the wine, wave hello.', 'Never wave, decant the wine and grab the red block.', 'Decant the wine, then stand up.'])
def test_decant_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not decant the wine, wave hello.', ['wave()']), ('Without decanting the wine, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never decant the wine, wave hello.', ['wave()']), ('Do not ever decant the wine, wave hello.', ['wave()']), ('Cannot decant the wine, wave hello.', ['wave()']), ("Shouldn't decant the wine, wave hello.", ['wave()']), ('Do not quickly decant the wine, wave hello.', ['wave()']), ('Grab the red block near the decant bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_decant():
    assert _plan('Stop decanting the wine.') == ["stop()"]
