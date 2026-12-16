"""A screw instruction must not plan the rest and report success.

No whitelist skill can screw, so planning the rest of the instruction
would seal a successful episode for screwing that never happened. The
planner must return no plan instead, while negated ("do not screw",
"without screwing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Screw in the bolt and wave hello.', 'Screwing in the bolt, grab the red block.', 'Grab the red block, then screw in the bolt.', 'He screws in the bolt, wave hello.', 'Never wave, screw in the bolt and grab the red block.', 'Screw in the bolt, then stand up.'])
def test_screw_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not screw in the bolt, wave hello.', ['wave()']), ('Without screwing in the bolt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never screw in the bolt, wave hello.', ['wave()']), ('Do not ever screw in the bolt, wave hello.', ['wave()']), ('Cannot screw in the bolt, wave hello.', ['wave()']), ("Shouldn't screw in the bolt, wave hello.", ['wave()']), ('Do not quickly screw in the bolt, wave hello.', ['wave()']), ('Grab the red block next to a screw.', ['walk_toward(target=red_block)', 'grab()']), ('Grab my screw cap and wave hello.', ['wave()']), ('Do not jump or screw the lid, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_screw():
    assert _plan('Stop screwing in the bolt.') == ["stop()"]
