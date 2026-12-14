"""Sift instruction must not plan the rest and report success.

No whitelist skill can sift (flour), so "Sift the flour and wave hello." planning the
rest would seal a successful episode for sifting that never
happened. The planner must return no plan instead, while negated
("do not sift", "without sifting") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sift the flour and wave hello.', 'Sifting the flour, grab the red block.', 'Put the red block in the box, then sift the flour.', 'She sifts, wave hello.', 'Sift it and wave hello.', 'Never wave, sift and grab the red block.', 'Sift, then stand up.', 'Sift and kick the ball.', 'Sifting the flour, follow the line.', 'After you sifted the flour, wave hello.'])
def test_sift_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sift, wave hello.', ['wave()']), ('Without sifting, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sift, wave hello.', ['wave()']), ('Do not ever sift, wave hello.', ['wave()']), ('Without ever sifting, wave hello.', ['wave()'])])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sift():
    assert _plan("Stop sifting.") == ["stop()"]
