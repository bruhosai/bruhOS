"""Forge instruction must not plan the rest and report success.

No whitelist skill can forge, so planning the rest of the instruction
would seal a successful episode for forging that never happened. The
planner must return no plan instead, while negated ("do not forge",
"without forging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Forge the steel and wave hello.', 'Forging the steel, grab the red block.', 'Grab the red block, then forge the steel.', 'He forges the steel, wave hello.', 'Never wave, forge the steel and grab the red block.', 'Forge the steel, then stand up.'])
def test_forge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not forge the steel, wave hello.', ['wave()']), ('Without forging the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never forge the steel, wave hello.', ['wave()']), ('Do not ever forge the steel, wave hello.', ['wave()']), ('Cannot forge the steel, wave hello.', ['wave()']), ("Shouldn't forge the steel, wave hello.", ['wave()']), ('Do not quickly forge the steel, wave hello.', ['wave()']), ('Grab the red block near the forge.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the hand forged red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_forge():
    assert _plan('Stop forging the steel.') == ["stop()"]
