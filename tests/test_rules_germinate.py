"""Germinate instruction must not plan the rest and report success.

No whitelist skill can germinate, so planning the rest of the instruction
would seal a successful episode for germinating that never happened. The
planner must return no plan instead, while negated ("do not germinate",
"without germinating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Germinate the seeds and wave hello.', 'Germinating the seeds, grab the red block.', 'Grab the red block, then germinate the seeds.', 'He germinates the seeds, wave hello.', 'Never wave, germinate the seeds and grab the red block.', 'Germinate the seeds, then stand up.', 'After you germinated the seeds, wave hello.'])
def test_germinate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not germinate the seeds, wave hello.', ['wave()']), ('Without germinating the seeds, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never germinate the seeds, wave hello.', ['wave()']), ('Do not ever germinate the seeds, wave hello.', ['wave()']), ('Cannot germinate the seeds, wave hello.', ['wave()']), ("Shouldn't germinate the seeds, wave hello.", ['wave()']), ('Do not quickly germinate the seeds, wave hello.', ['wave()']), ('Grab the germinated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the germinate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_germinate():
    assert _plan("Stop germinating the seeds.") == ["stop()"]
