"""Rubricate instruction must not plan the rest and report success.

No whitelist skill can rubricate, so planning the rest of the instruction
would seal a successful episode for rubricating that never happened. The
planner must return no plan instead, while negated ("do not rubricate",
"without rubricating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rubricate the manuscript and wave hello.', 'Rubricating the manuscript, grab the red block.', 'Grab the red block, then rubricate the manuscript.', 'He rubricates the manuscript, wave hello.', 'Never wave, rubricate the manuscript and grab the red block.', 'Rubricate the manuscript, then stand up.', 'After you rubricated the manuscript, wave hello.'])
def test_rubricate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rubricate the manuscript, wave hello.', ['wave()']), ('Without rubricating the manuscript, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rubricate the manuscript, wave hello.', ['wave()']), ('Do not ever rubricate the manuscript, wave hello.', ['wave()']), ('Cannot rubricate the manuscript, wave hello.', ['wave()']), ("Shouldn't rubricate the manuscript, wave hello.", ['wave()']), ('Do not quickly rubricate the manuscript, wave hello.', ['wave()']), ('Grab the rubricated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the rubricated manuscript.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rubricate():
    assert _plan("Stop rubricating the manuscript.") == ["stop()"]
