"""Shut instruction must not plan the rest and report success.

No whitelist skill can shut, so planning the rest of the instruction
would seal a successful episode for shutting that never happened. The
planner must return no plan instead, while negated ("do not shut",
"without shutting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shut the lid and wave hello.', 'Shutting the lid, grab the red block.', 'Grab the red block, then shut the lid.', 'He shuts the lid, wave hello.', 'Never wave, shut the lid and grab the red block.', 'Shut the lid, then stand up.'])
def test_shut_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shut the lid, wave hello.', ['wave()']), ('Without shutting the lid, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shut the lid, wave hello.', ['wave()']), ('Do not ever shut the lid, wave hello.', ['wave()']), ('Cannot shut the lid, wave hello.', ['wave()']), ("Shouldn't shut the lid, wave hello.", ['wave()']), ('Do not quickly shut the lid, wave hello.', ['wave()']), ('Grab the red block near the shut bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shut():
    assert _plan('Stop shutting the lid.') == ["stop()"]
