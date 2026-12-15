"""Cobble instruction must not plan the rest and report success.

No whitelist skill can cobble, so planning the rest of the instruction
would seal a successful episode for cobbling that never happened. The
planner must return no plan instead, while negated ("do not cobble",
"without cobbling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cobble the shoe and wave hello.', 'Cobbling the shoe, grab the red block.', 'Grab the red block, then cobble the shoe.', 'He cobbles the shoe, wave hello.', 'Never wave, cobble the shoe and grab the red block.', 'Cobble the shoe, then stand up.', 'After you cobbled the shoe, wave hello.'])
def test_cobble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cobble the shoe, wave hello.', ['wave()']), ('Without cobbling the shoe, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cobble the shoe, wave hello.', ['wave()']), ('Do not ever cobble the shoe, wave hello.', ['wave()']), ('Cannot cobble the shoe, wave hello.', ['wave()']), ("Shouldn't cobble the shoe, wave hello.", ['wave()']), ('Do not quickly cobble the shoe, wave hello.', ['wave()']), ('Grab the cobbled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the cobbled shoe.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cobble():
    assert _plan("Stop cobbling the shoe.") == ["stop()"]
