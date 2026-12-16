"""Blanch instruction must not plan the rest and report success.

No whitelist skill can blanch, so planning the rest of the instruction
would seal a successful episode for blanching that never happened. The
planner must return no plan instead, while negated ("do not blanch",
"without blanching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Blanch the almonds and wave hello.', 'Blanching the almonds, grab the red block.', 'Grab the red block, then blanch the almonds.', 'He blanches the almonds, wave hello.', 'Never wave, blanch the almonds and grab the red block.', 'Blanch the almonds, then stand up.'])
def test_blanch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not blanch the almonds, wave hello.', ['wave()']), ('Without blanching the almonds, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never blanch the almonds, wave hello.', ['wave()']), ('Do not ever blanch the almonds, wave hello.', ['wave()']), ('Cannot blanch the almonds, wave hello.', ['wave()']), ("Shouldn't blanch the almonds, wave hello.", ['wave()']), ('Do not quickly blanch the almonds, wave hello.', ['wave()']), ('Grab the red block near the blanch bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blanch():
    assert _plan('Stop blanching the almonds.') == ["stop()"]
