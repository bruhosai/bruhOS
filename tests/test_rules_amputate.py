"""Amputate instruction must not plan the rest and report success.

No whitelist skill can amputate, so planning the rest of the instruction
would seal a successful episode for amputating that never happened. The
planner must return no plan instead, while negated ("do not amputate",
"without amputating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Amputate the leg and wave hello.', 'Amputating the leg, grab the red block.', 'Grab the red block, then amputate the leg.', 'He amputates the leg, wave hello.', 'Never wave, amputate the leg and grab the red block.', 'Amputate the leg, then stand up.', 'After you amputated the leg, wave hello.'])
def test_amputate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not amputate the leg, wave hello.', ['wave()']), ('Without amputating the leg, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never amputate the leg, wave hello.', ['wave()']), ('Do not ever amputate the leg, wave hello.', ['wave()']), ('Cannot amputate the leg, wave hello.', ['wave()']), ("Shouldn't amputate the leg, wave hello.", ['wave()']), ('Do not quickly amputate the leg, wave hello.', ['wave()']), ('Grab the amputated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the amputate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_amputate():
    assert _plan("Stop amputating the leg.") == ["stop()"]
