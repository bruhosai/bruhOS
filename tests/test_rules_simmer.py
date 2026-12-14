"""Simmer instruction must not plan the rest and report success.

No whitelist skill can simmer (sauce), so "Simmer the sauce and wave hello." planning the
rest would seal a successful episode for simmering that never
happened. The planner must return no plan instead, while negated
("do not simmer", "without simmering") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Simmer the sauce and wave hello.', 'Simmering the sauce, grab the red block.', 'Put the red block in the box, then simmer the sauce.', 'She simmers, wave hello.', 'Simmer it and wave hello.', 'Never wave, simmer and grab the red block.', 'Simmer, then stand up.', 'Simmer and kick the ball.', 'Simmering the sauce, follow the line.', 'After you simmered the sauce, wave hello.'])
def test_simmer_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not simmer, wave hello.', ['wave()']), ('Without simmering, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never simmer, wave hello.', ['wave()']), ('Do not ever simmer, wave hello.', ['wave()']), ('Without ever simmering, wave hello.', ['wave()'])])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_simmer():
    assert _plan("Stop simmering.") == ["stop()"]
