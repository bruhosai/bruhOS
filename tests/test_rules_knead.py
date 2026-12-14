"""Knead instruction must not plan the rest and report success.

No whitelist skill can knead (dough), so "Knead the dough and wave hello." planning the
rest would seal a successful episode for kneading that never
happened. The planner must return no plan instead, while negated
("do not knead", "without kneading") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Knead the dough and wave hello.', 'Kneading the dough, grab the red block.', 'Put the red block in the box, then knead the dough.', 'She kneads, wave hello.', 'Knead it and wave hello.', 'Never wave, knead and grab the red block.', 'Knead, then stand up.', 'Knead and kick the ball.', 'Kneading the dough, follow the line.', 'After you kneaded the dough, wave hello.'])
def test_knead_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not knead, wave hello.', ['wave()']), ('Without kneading, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never knead, wave hello.', ['wave()']), ('Do not ever knead, wave hello.', ['wave()']), ('Without ever kneading, wave hello.', ['wave()'])])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_knead():
    assert _plan("Stop kneading.") == ["stop()"]
