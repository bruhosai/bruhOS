"""Arbitrate instruction must not plan the rest and report success.

No whitelist skill can arbitrate, so planning the rest of the instruction
would seal a successful episode for arbitrating that never happened. The
planner must return no plan instead, while negated ("do not arbitrate",
"without arbitrating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Arbitrate the dispute and wave hello.', 'Arbitrating the dispute, grab the red block.', 'Grab the red block, then arbitrate the dispute.', 'He arbitrates the dispute, wave hello.', 'Never wave, arbitrate the dispute and grab the red block.', 'Arbitrate the dispute, then stand up.', 'After you arbitrated the dispute, wave hello.'])
def test_arbitrate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not arbitrate the dispute, wave hello.', ['wave()']), ('Without arbitrating the dispute, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never arbitrate the dispute, wave hello.', ['wave()']), ('Do not ever arbitrate the dispute, wave hello.', ['wave()']), ('Cannot arbitrate the dispute, wave hello.', ['wave()']), ("Shouldn't arbitrate the dispute, wave hello.", ['wave()']), ('Do not quickly arbitrate the dispute, wave hello.', ['wave()']), ('Grab the arbitrated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the arbitrate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_arbitrate():
    assert _plan("Stop arbitrating the dispute.") == ["stop()"]
