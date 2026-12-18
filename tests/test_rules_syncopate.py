"""Syncopate instruction must not plan the rest and report success.

No whitelist skill can syncopate, so planning the rest of the instruction
would seal a successful episode for syncopating that never happened. The
planner must return no plan instead, while negated ("do not syncopate",
"without syncopating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Syncopate the rhythm and wave hello.', 'Syncopating the rhythm, grab the red block.', 'Grab the red block, then syncopate the rhythm.', 'He syncopates the rhythm, wave hello.', 'Never wave, syncopate the rhythm and grab the red block.', 'Syncopate the rhythm, then stand up.', 'After you syncopated the rhythm, wave hello.'])
def test_syncopate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not syncopate the rhythm, wave hello.', ['wave()']), ('Without syncopating the rhythm, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never syncopate the rhythm, wave hello.', ['wave()']), ('Do not ever syncopate the rhythm, wave hello.', ['wave()']), ('Cannot syncopate the rhythm, wave hello.', ['wave()']), ("Shouldn't syncopate the rhythm, wave hello.", ['wave()']), ('Do not quickly syncopate the rhythm, wave hello.', ['wave()']), ('Grab the syncopated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the syncopate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_syncopate():
    assert _plan("Stop syncopating the rhythm.") == ["stop()"]
