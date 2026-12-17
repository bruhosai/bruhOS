"""Desiccate instruction must not plan the rest and report success.

No whitelist skill can desiccate, so planning the rest of the instruction
would seal a successful episode for desiccating that never happened. The
planner must return no plan instead, while negated ("do not desiccate",
"without desiccating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Desiccate the herbs and wave hello.', 'Desiccating the herbs, grab the red block.', 'Grab the red block, then desiccate the herbs.', 'He desiccates the herbs, wave hello.', 'Never wave, desiccate the herbs and grab the red block.', 'Desiccate the herbs, then stand up.', 'After you desiccated the herbs, wave hello.'])
def test_desiccate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not desiccate the herbs, wave hello.', ['wave()']), ('Without desiccating the herbs, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never desiccate the herbs, wave hello.', ['wave()']), ('Do not ever desiccate the herbs, wave hello.', ['wave()']), ('Cannot desiccate the herbs, wave hello.', ['wave()']), ("Shouldn't desiccate the herbs, wave hello.", ['wave()']), ('Do not quickly desiccate the herbs, wave hello.', ['wave()']), ('Grab the desiccated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the desiccate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_desiccate():
    assert _plan("Stop desiccating the herbs.") == ["stop()"]
