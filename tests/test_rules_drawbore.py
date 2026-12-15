"""Drawbore instruction must not plan the rest and report success.

No whitelist skill can drawbore, so planning the rest of the instruction
would seal a successful episode for drawboring that never happened. The
planner must return no plan instead, while negated ("do not drawbore",
"without drawboring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Drawbore the joint and wave hello.', 'Drawboring the joint, grab the red block.', 'Grab the red block, then drawbore the joint.', 'He drawbores the joint, wave hello.', 'Never wave, drawbore the joint and grab the red block.', 'Drawbore the joint, then stand up.', 'After you drawbored the joint, wave hello.'])
def test_drawbore_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not drawbore the joint, wave hello.', ['wave()']), ('Without drawboring the joint, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never drawbore the joint, wave hello.', ['wave()']), ('Do not ever drawbore the joint, wave hello.', ['wave()']), ('Cannot drawbore the joint, wave hello.', ['wave()']), ("Shouldn't drawbore the joint, wave hello.", ['wave()']), ('Do not quickly drawbore the joint, wave hello.', ['wave()']), ('Grab the drawbored red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the drawbored joint.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_drawbore():
    assert _plan("Stop drawboring the joint.") == ["stop()"]
