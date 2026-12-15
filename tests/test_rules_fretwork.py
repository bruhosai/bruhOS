"""Fretwork instruction must not plan the rest and report success.

No whitelist skill can fretwork, so planning the rest of the instruction
would seal a successful episode for fretworking that never happened. The
planner must return no plan instead, while negated ("do not fretwork",
"without fretworking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fretwork the panel and wave hello.', 'Fretworking the panel, grab the red block.', 'Grab the red block, then fretwork the panel.', 'He fretworks the panel, wave hello.', 'Never wave, fretwork the panel and grab the red block.', 'Fretwork the panel, then stand up.', 'After you fretworked the panel, wave hello.'])
def test_fretwork_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fretwork the panel, wave hello.', ['wave()']), ('Without fretworking the panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fretwork the panel, wave hello.', ['wave()']), ('Do not ever fretwork the panel, wave hello.', ['wave()']), ('Cannot fretwork the panel, wave hello.', ['wave()']), ("Shouldn't fretwork the panel, wave hello.", ['wave()']), ('Do not quickly fretwork the panel, wave hello.', ['wave()']), ('Grab the fretworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the fretworked panel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fretwork():
    assert _plan("Stop fretworking the panel.") == ["stop()"]
