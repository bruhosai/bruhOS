"""Mince instruction must not plan the rest and report success.

No whitelist skill can mince (garlic), so "Mince the garlic and wave hello." planning the
rest would seal a successful episode for mincing that never
happened. The planner must return no plan instead, while negated
("do not mince", "without mincing") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mince the garlic and wave hello.', 'Mincing the garlic, grab the red block.', 'Put the red block in the box, then mince the garlic.', 'She minces, wave hello.', 'Mince it and wave hello.', 'Never wave, mince and grab the red block.', 'Mince, then stand up.', 'Mince and kick the ball.', 'Mincing the garlic, follow the line.', 'After you minced the garlic, wave hello.'])
def test_mince_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mince, wave hello.', ['wave()']), ('Without mincing, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mince, wave hello.', ['wave()']), ('Do not ever mince, wave hello.', ['wave()']), ('Without ever mincing, wave hello.', ['wave()'])])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mince():
    assert _plan("Stop mincing.") == ["stop()"]
