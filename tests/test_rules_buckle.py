"""Buckle instruction must not plan the rest and report success.

No whitelist skill can buckle, so planning the rest of the instruction
would seal a successful episode for buckling that never happened. The
planner must return no plan instead, while negated ("do not buckle",
"without buckling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Buckle the strap and wave hello.', 'Buckling the strap, grab the red block.', 'Grab the red block, then buckle the strap.', 'He buckles the strap, wave hello.', 'Never wave, buckle the strap and grab the red block.', 'Buckle the strap, then stand up.'])
def test_buckle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not buckle the strap, wave hello.', ['wave()']), ('Without buckling the strap, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never buckle the strap, wave hello.', ['wave()']), ('Do not ever buckle the strap, wave hello.', ['wave()']), ('Cannot buckle the strap, wave hello.', ['wave()']), ("Shouldn't buckle the strap, wave hello.", ['wave()']), ('Do not quickly buckle the strap, wave hello.', ['wave()']), ('Grab the red block near the buckle bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_buckle():
    assert _plan('Stop buckling the strap.') == ["stop()"]
