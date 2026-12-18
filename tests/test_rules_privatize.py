"""Privatize instruction must not plan the rest and report success.

No whitelist skill can privatize, so planning the rest of the instruction
would seal a successful episode for privatizing that never happened. The
planner must return no plan instead, while negated ("do not privatize",
"without privatizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Privatize the company and wave hello.', 'Privatizing the company, grab the red block.', 'Grab the red block, then privatize the company.', 'He privatizes the company, wave hello.', 'Never wave, privatize the company and grab the red block.', 'Privatize the company, then stand up.', 'After you privatized the company, wave hello.'])
def test_privatize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not privatize the company, wave hello.', ['wave()']), ('Without privatizing the company, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never privatize the company, wave hello.', ['wave()']), ('Do not ever privatize the company, wave hello.', ['wave()']), ('Cannot privatize the company, wave hello.', ['wave()']), ("Shouldn't privatize the company, wave hello.", ['wave()']), ('Do not quickly privatize the company, wave hello.', ['wave()']), ('Grab the privatized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the privatize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_privatize():
    assert _plan("Stop privatizing the company.") == ["stop()"]
