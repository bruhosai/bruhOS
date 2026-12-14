"""Mash instruction must not plan the rest and report success.

No whitelist skill can mash (potatoes), so "Mash the potatoes and wave hello." planning the
rest would seal a successful episode for mashing that never
happened. The planner must return no plan instead, while negated
("do not mash", "without mashing") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mash the potatoes and wave hello.', 'Mashing the potatoes, grab the red block.', 'Put the red block in the box, then mash the potatoes.', 'She mashes, wave hello.', 'Mash it and wave hello.', 'Never wave, mash and grab the red block.', 'Mash, then stand up.', 'Mash and kick the ball.', 'Mashing the potatoes, follow the line.', 'After you mashed the potatoes, wave hello.'])
def test_mash_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mash, wave hello.', ['wave()']), ('Without mashing, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mash, wave hello.', ['wave()']), ('Do not ever mash, wave hello.', ['wave()']), ('Wave, this is a mashup.', ['wave()'])])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mash():
    assert _plan("Stop mashing.") == ["stop()"]
