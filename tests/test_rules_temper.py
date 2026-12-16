"""Temper instruction must not plan the rest and report success.

No whitelist skill can temper, so planning the rest of the instruction
would seal a successful episode for tempering that never happened. The
planner must return no plan instead, while negated ("do not temper",
"without tempering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Temper the steel and wave hello.', 'Tempering the steel, grab the red block.', 'Grab the red block, then temper the steel.', 'He tempers the steel, wave hello.', 'Never wave, temper the steel and grab the red block.', 'Temper the steel, then stand up.'])
def test_temper_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not temper the steel, wave hello.', ['wave()']), ('Without tempering the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never temper the steel, wave hello.', ['wave()']), ('Do not ever temper the steel, wave hello.', ['wave()']), ('Cannot temper the steel, wave hello.', ['wave()']), ("Shouldn't temper the steel, wave hello.", ['wave()']), ('Do not quickly temper the steel, wave hello.', ['wave()']), ('Wave hello and keep the temper.', ['wave()']), ('Grab the heat tempered red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_temper():
    assert _plan('Stop tempering the steel.') == ["stop()"]
