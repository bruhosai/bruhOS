"""Ride instruction must not plan the rest and report success.

No whitelist skill can ride, so planning the rest of the instruction
would seal a successful episode for riding that never happened. The
planner must return no plan instead, while negated ("do not ride",
"without riding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ride the bike and wave hello.', 'Riding the bike, grab the red block.', 'Grab the red block, then ride the bike.', 'He rides the bike, wave hello.', 'Never wave, ride the bike and grab the red block.', 'Ride the bike, then stand up.'])
def test_ride_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ride the bike, wave hello.', ['wave()']), ('Without riding the bike, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ride the bike, wave hello.', ['wave()']), ('Do not ever ride the bike, wave hello.', ['wave()']), ('Cannot ride the bike, wave hello.', ['wave()']), ("Shouldn't ride the bike, wave hello.", ['wave()']), ('Do not quickly ride the bike, wave hello.', ['wave()']), ('Grab the red block near the ride entrance.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ride():
    assert _plan('Stop riding the bike.') == ["stop()"]
