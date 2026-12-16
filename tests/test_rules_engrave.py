"""Engrave instruction must not plan the rest and report success.

No whitelist skill can engrave, so planning the rest of the instruction
would seal a successful episode for engraving that never happened. The
planner must return no plan instead, while negated ("do not engrave",
"without engraving") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Engrave the block and wave hello.', 'Engraving the block, grab the red block.', 'Grab the red block, then engrave the block.', 'He engraves the block, wave hello.', 'Never wave, engrave the block and grab the red block.', 'Engrave the block, then stand up.'])
def test_engrave_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not engrave the block, wave hello.', ['wave()']), ('Without engraving the block, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never engrave the block, wave hello.', ['wave()']), ('Do not ever engrave the block, wave hello.', ['wave()']), ('Cannot engrave the block, wave hello.', ['wave()']), ("Shouldn't engrave the block, wave hello.", ['wave()']), ('Do not quickly engrave the block, wave hello.', ['wave()']), ('Grab the engraving red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_engrave():
    assert _plan('Stop engraving the block.') == ["stop()"]
