"""Adjudicate instruction must not plan the rest and report success.

No whitelist skill can adjudicate, so planning the rest of the instruction
would seal a successful episode for adjudicating that never happened. The
planner must return no plan instead, while negated ("do not adjudicate",
"without adjudicating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Adjudicate the case and wave hello.', 'Adjudicating the case, grab the red block.', 'Grab the red block, then adjudicate the case.', 'He adjudicates the case, wave hello.', 'Never wave, adjudicate the case and grab the red block.', 'Adjudicate the case, then stand up.', 'After you adjudicated the case, wave hello.'])
def test_adjudicate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not adjudicate the case, wave hello.', ['wave()']), ('Without adjudicating the case, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never adjudicate the case, wave hello.', ['wave()']), ('Do not ever adjudicate the case, wave hello.', ['wave()']), ('Cannot adjudicate the case, wave hello.', ['wave()']), ("Shouldn't adjudicate the case, wave hello.", ['wave()']), ('Do not quickly adjudicate the case, wave hello.', ['wave()']), ('Grab the adjudicated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the adjudicate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_adjudicate():
    assert _plan("Stop adjudicating the case.") == ["stop()"]
