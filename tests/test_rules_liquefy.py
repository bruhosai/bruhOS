"""Liquefy instruction must not plan the rest and report success.

No whitelist skill can liquefy, so planning the rest of the instruction
would seal a successful episode for liquefying that never happened. The
planner must return no plan instead, while negated ("do not liquefy",
"without liquefying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Liquefy the gas and wave hello.', 'Liquefying the gas, grab the red block.', 'Grab the red block, then liquefy the gas.', 'He liquefies the gas, wave hello.', 'Never wave, liquefy the gas and grab the red block.', 'Liquefy the gas, then stand up.', 'After you liquefied the gas, wave hello.'])
def test_liquefy_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not liquefy the gas, wave hello.', ['wave()']), ('Without liquefying the gas, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never liquefy the gas, wave hello.', ['wave()']), ('Do not ever liquefy the gas, wave hello.', ['wave()']), ('Cannot liquefy the gas, wave hello.', ['wave()']), ("Shouldn't liquefy the gas, wave hello.", ['wave()']), ('Do not quickly liquefy the gas, wave hello.', ['wave()']), ('Grab the liquefied red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the liquefy.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_liquefy():
    assert _plan("Stop liquefying the gas.") == ["stop()"]
