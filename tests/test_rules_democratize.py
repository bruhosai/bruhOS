"""Democratize instruction must not plan the rest and report success.

No whitelist skill can democratize, so planning the rest of the instruction
would seal a successful episode for democratizing that never happened. The
planner must return no plan instead, while negated ("do not democratize",
"without democratizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Democratize the council and wave hello.', 'Democratizing the council, grab the red block.', 'Grab the red block, then democratize the council.', 'He democratizes the council, wave hello.', 'Never wave, democratize the council and grab the red block.', 'Democratize the council, then stand up.', 'After you democratized the council, wave hello.'])
def test_democratize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not democratize the council, wave hello.', ['wave()']), ('Without democratizing the council, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never democratize the council, wave hello.', ['wave()']), ('Do not ever democratize the council, wave hello.', ['wave()']), ('Cannot democratize the council, wave hello.', ['wave()']), ("Shouldn't democratize the council, wave hello.", ['wave()']), ('Do not quickly democratize the council, wave hello.', ['wave()']), ('Grab the democratized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the democratize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_democratize():
    assert _plan("Stop democratizing the council.") == ["stop()"]
