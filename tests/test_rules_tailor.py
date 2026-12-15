"""Tailor instruction must not plan the rest and report success.

No whitelist skill can tailor, so planning the rest of the instruction
would seal a successful episode for tailoring that never happened. The
planner must return no plan instead, while negated ("do not tailor",
"without tailoring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tailor the jacket and wave hello.', 'Tailoring the jacket, grab the red block.', 'Grab the red block, then tailor the jacket.', 'He tailors the jacket, wave hello.', 'Never wave, tailor the jacket and grab the red block.', 'Tailor the jacket, then stand up.', 'After you tailored the jacket, wave hello.'])
def test_tailor_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tailor the jacket, wave hello.', ['wave()']), ('Without tailoring the jacket, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tailor the jacket, wave hello.', ['wave()']), ('Do not ever tailor the jacket, wave hello.', ['wave()']), ('Cannot tailor the jacket, wave hello.', ['wave()']), ("Shouldn't tailor the jacket, wave hello.", ['wave()']), ('Do not quickly tailor the jacket, wave hello.', ['wave()']), ('Grab the tailored red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the tailored jacket.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tailor():
    assert _plan("Stop tailoring the jacket.") == ["stop()"]
