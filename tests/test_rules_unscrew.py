"""A unscrew instruction must not plan the rest and report success.

No whitelist skill can unscrew, so planning the rest of the instruction
would seal a successful episode for unscrewing that never happened. The
planner must return no plan instead, while negated ("do not unscrew",
"without unscrewing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Unscrew the bolt and wave hello.', 'Unscrewing the bolt, grab the red block.', 'Grab the red block, then unscrew the bolt.', 'He unscrews the bolt, wave hello.', 'Never wave, unscrew the bolt and grab the red block.', 'Unscrew the bolt, then stand up.'])
def test_unscrew_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not unscrew the bolt, wave hello.', ['wave()']), ('Without unscrewing the bolt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never unscrew the bolt, wave hello.', ['wave()']), ('Do not ever unscrew the bolt, wave hello.', ['wave()']), ('Cannot unscrew the bolt, wave hello.', ['wave()']), ("Shouldn't unscrew the bolt, wave hello.", ['wave()']), ('Do not quickly unscrew the bolt, wave hello.', ['wave()']), ('Do not wave or unscrew the lid, grab the red block.', ['wave()']), ('Do not jump or unscrew the lid, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Without waving or unscrewing the lid, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unscrew():
    assert _plan('Stop unscrewing the bolt.') == ["stop()"]
