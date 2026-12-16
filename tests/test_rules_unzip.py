"""Unzip instruction must not plan the rest and report success.

No whitelist skill can unzip, so planning the rest of the instruction
would seal a successful episode for unzipping that never happened. The
planner must return no plan instead, while negated ("do not unzip",
"without unzipping") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Unzip the jacket and wave hello.', 'Unzipping the jacket, grab the red block.', 'Grab the red block, then unzip the jacket.', 'He unzips the jacket, wave hello.', 'Never wave, unzip the jacket and grab the red block.', 'Unzip the jacket, then stand up.'])
def test_unzip_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not unzip the jacket, wave hello.', ['wave()']), ('Without unzipping the jacket, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never unzip the jacket, wave hello.', ['wave()']), ('Do not ever unzip the jacket, wave hello.', ['wave()']), ('Cannot unzip the jacket, wave hello.', ['wave()']), ("Shouldn't unzip the jacket, wave hello.", ['wave()']), ('Do not quickly unzip the jacket, wave hello.', ['wave()']), ('Grab the unzipped red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unzip():
    assert _plan('Stop unzipping the jacket.') == ["stop()"]
