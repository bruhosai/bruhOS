"""Transplant instruction must not plan the rest and report success.

No whitelist skill can transplant, so planning the rest of the instruction
would seal a successful episode for transplanting that never happened. The
planner must return no plan instead, while negated ("do not transplant",
"without transplanting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Transplant the seedlings and wave hello.', 'Transplanting the seedlings, grab the red block.', 'Grab the red block, then transplant the seedlings.', 'He transplants the seedlings, wave hello.', 'Never wave, transplant the seedlings and grab the red block.', 'Transplant the seedlings, then stand up.', 'After you transplanted the seedlings, wave hello.'])
def test_transplant_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not transplant the seedlings, wave hello.', ['wave()']), ('Without transplanting the seedlings, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never transplant the seedlings, wave hello.', ['wave()']), ('Do not ever transplant the seedlings, wave hello.', ['wave()']), ('Cannot transplant the seedlings, wave hello.', ['wave()']), ("Shouldn't transplant the seedlings, wave hello.", ['wave()']), ('Do not quickly transplant the seedlings, wave hello.', ['wave()']), ('Grab the transplanted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the transplant.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_transplant():
    assert _plan("Stop transplanting the seedlings.") == ["stop()"]
