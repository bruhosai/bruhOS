"""Flare instruction must not plan the rest and report success.

No whitelist skill can flare, so planning the rest of the instruction
would seal a successful episode for flaring that never happened. The
planner must return no plan instead, while negated ("do not flare",
"without flaring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flare the tube end and wave hello.', 'Flaring the tube end, grab the red block.', 'Grab the red block, then flare the tube end.', 'He flares the tube end, wave hello.', 'Never wave, flare the tube end and grab the red block.', 'Flare the tube end, then stand up.', 'After you flared the tube end, wave hello.'])
def test_flare_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flare the tube end, wave hello.', ['wave()']), ('Without flaring the tube end, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flare the tube end, wave hello.', ['wave()']), ('Do not ever flare the tube end, wave hello.', ['wave()']), ('Cannot flare the tube end, wave hello.', ['wave()']), ("Shouldn't flare the tube end, wave hello.", ['wave()']), ('Do not quickly flare the tube end, wave hello.', ['wave()']), ('Grab the flared red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the flared tube.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flare():
    assert _plan("Stop flaring the tube end.") == ["stop()"]
