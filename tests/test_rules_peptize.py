"""Peptize instruction must not plan the rest and report success.

No whitelist skill can peptize, so planning the rest of the instruction
would seal a successful episode for peptizing that never happened. The
planner must return no plan instead, while negated ("do not peptize",
"without peptizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Peptize the gel and wave hello.', 'Peptizing the gel, grab the red block.', 'Grab the red block, then peptize the gel.', 'He peptizes the gel, wave hello.', 'Never wave, peptize the gel and grab the red block.', 'Peptize the gel, then stand up.', 'After you peptized the gel, wave hello.'])
def test_peptize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not peptize the gel, wave hello.', ['wave()']), ('Without peptizing the gel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never peptize the gel, wave hello.', ['wave()']), ('Do not ever peptize the gel, wave hello.', ['wave()']), ('Cannot peptize the gel, wave hello.', ['wave()']), ("Shouldn't peptize the gel, wave hello.", ['wave()']), ('Do not quickly peptize the gel, wave hello.', ['wave()']), ('Grab the peptized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the peptized gel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_peptize():
    assert _plan("Stop peptizing the gel.") == ["stop()"]
