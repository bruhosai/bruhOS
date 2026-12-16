"""Blanchproof instruction must not plan the rest and report success.

No whitelist skill can blanchproof, so planning the rest of the instruction
would seal a successful episode for blanchproofing that never happened. The
planner must return no plan instead, while negated ("do not blanchproof",
"without blanchproofing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Blanchproof the almonds and wave hello.', 'Blanchproofing the almonds, grab the red block.', 'Grab the red block, then blanchproof the almonds.', 'He blanchproofs the almonds, wave hello.', 'Never wave, blanchproof the almonds and grab the red block.', 'Blanchproof the almonds, then stand up.', 'After you blanchproofed the almonds, wave hello.'])
def test_blanchproof_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not blanchproof the almonds, wave hello.', ['wave()']), ('Without blanchproofing the almonds, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never blanchproof the almonds, wave hello.', ['wave()']), ('Do not ever blanchproof the almonds, wave hello.', ['wave()']), ('Cannot blanchproof the almonds, wave hello.', ['wave()']), ("Shouldn't blanchproof the almonds, wave hello.", ['wave()']), ('Do not quickly blanchproof the almonds, wave hello.', ['wave()']), ('Grab the blanchproofed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the blanchproofed almonds.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blanchproof():
    assert _plan("Stop blanchproofing the almonds.") == ["stop()"]
