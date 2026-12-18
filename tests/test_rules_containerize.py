"""Containerize instruction must not plan the rest and report success.

No whitelist skill can containerize, so planning the rest of the instruction
would seal a successful episode for containerizing that never happened. The
planner must return no plan instead, while negated ("do not containerize",
"without containerizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Containerize the application and wave hello.', 'Containerizing the application, grab the red block.', 'Grab the red block, then containerize the application.', 'He containerizes the application, wave hello.', 'Never wave, containerize the application and grab the red block.', 'Containerize the application, then stand up.', 'After you containerized the application, wave hello.'])
def test_containerize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not containerize the application, wave hello.', ['wave()']), ('Without containerizing the application, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never containerize the application, wave hello.', ['wave()']), ('Do not ever containerize the application, wave hello.', ['wave()']), ('Cannot containerize the application, wave hello.', ['wave()']), ("Shouldn't containerize the application, wave hello.", ['wave()']), ('Do not quickly containerize the application, wave hello.', ['wave()']), ('Grab the containerized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the containerize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_containerize():
    assert _plan("Stop containerizing the application.") == ["stop()"]
