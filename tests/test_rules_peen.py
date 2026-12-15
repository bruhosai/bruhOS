"""Peen instruction must not plan the rest and report success.

No whitelist skill can peen, so planning the rest of the instruction
would seal a successful episode for peening that never happened. The
planner must return no plan instead, while negated ("do not peen",
"without peening") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Peen the rivet and wave hello.', 'Peening the rivet, grab the red block.', 'Grab the red block, then peen the rivet.', 'He peens the rivet, wave hello.', 'Never wave, peen the rivet and grab the red block.', 'Peen the rivet, then stand up.', 'After you peened the rivet, wave hello.'])
def test_peen_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not peen the rivet, wave hello.', ['wave()']), ('Without peening the rivet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never peen the rivet, wave hello.', ['wave()']), ('Do not ever peen the rivet, wave hello.', ['wave()']), ('Cannot peen the rivet, wave hello.', ['wave()']), ("Shouldn't peen the rivet, wave hello.", ['wave()']), ('Do not quickly peen the rivet, wave hello.', ['wave()']), ('Grab the peened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the peened panel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_peen():
    assert _plan("Stop peening the rivet.") == ["stop()"]
