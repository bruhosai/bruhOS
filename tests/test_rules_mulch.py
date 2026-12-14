"""Mulch instruction must not plan the rest and report success.

No whitelist skill can mulch, so planning the rest of the instruction
would seal a successful episode for mulching that never happened. The
planner must return no plan instead, while negated ("do not mulch",
"without mulching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mulch the flower beds and wave hello.', 'Mulching the flower beds, grab the red block.', 'Grab the red block, then mulch the flower beds.', 'He mulches the flower beds, wave hello.', 'Never wave, mulch the flower beds and grab the red block.', 'Mulch the flower beds, then stand up.', 'After you mulched the flower beds, wave hello.'])
def test_mulch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mulch the flower beds, wave hello.', ['wave()']), ('Without mulching the flower beds, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mulch the flower beds, wave hello.', ['wave()']), ('Do not ever mulch the flower beds, wave hello.', ['wave()']), ('Cannot mulch the flower beds, wave hello.', ['wave()']), ("Shouldn't mulch the flower beds, wave hello.", ['wave()']), ('Do not quickly mulch the flower beds, wave hello.', ['wave()']), ('Grab the mulched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the mulch.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mulch():
    assert _plan("Stop mulching the flower beds.") == ["stop()"]
