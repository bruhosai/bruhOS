"""Thaw instruction must not plan the rest and report success.

No whitelist skill can thaw, so planning the rest of the instruction
would seal a successful episode for thawing that never happened. The
planner must return no plan instead, while negated ("do not thaw",
"without thawing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Thaw the peas and wave hello.', 'Thawing the peas, grab the red block.', 'Grab the red block, then thaw the peas.', 'He thaws the peas, wave hello.', 'Never wave, thaw the peas and grab the red block.', 'Thaw the peas, then stand up.'])
def test_thaw_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not thaw the peas, wave hello.', ['wave()']), ('Without thawing the peas, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never thaw the peas, wave hello.', ['wave()']), ('Do not ever thaw the peas, wave hello.', ['wave()']), ('Cannot thaw the peas, wave hello.', ['wave()']), ("Shouldn't thaw the peas, wave hello.", ['wave()']), ('Do not quickly thaw the peas, wave hello.', ['wave()']), ('Grab the thaw red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the thawing red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_thaw():
    assert _plan('Stop thawing the peas.') == ["stop()"]
