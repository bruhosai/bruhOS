"""Cauterize instruction must not plan the rest and report success.

No whitelist skill can cauterize, so planning the rest of the instruction
would seal a successful episode for cauterizing that never happened. The
planner must return no plan instead, while negated ("do not cauterize",
"without cauterizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cauterize the wound and wave hello.', 'Cauterizing the wound, grab the red block.', 'Grab the red block, then cauterize the wound.', 'He cauterizes the wound, wave hello.', 'Never wave, cauterize the wound and grab the red block.', 'Cauterize the wound, then stand up.', 'After you cauterized the wound, wave hello.'])
def test_cauterize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cauterize the wound, wave hello.', ['wave()']), ('Without cauterizing the wound, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cauterize the wound, wave hello.', ['wave()']), ('Do not ever cauterize the wound, wave hello.', ['wave()']), ('Cannot cauterize the wound, wave hello.', ['wave()']), ("Shouldn't cauterize the wound, wave hello.", ['wave()']), ('Do not quickly cauterize the wound, wave hello.', ['wave()']), ('Grab the cauterized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the cauterize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cauterize():
    assert _plan("Stop cauterizing the wound.") == ["stop()"]
