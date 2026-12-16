"""Recharge instruction must not plan the rest and report success.

No whitelist skill can recharge, so planning the rest of the instruction
would seal a successful episode for recharging that never happened. The
planner must return no plan instead, while negated ("do not recharge",
"without recharging", coordinated "do not grab or recharge"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
recharge bin", "my red recharge bin", "the freshly recharged red block") --
and passive descriptions ("the red block that was recharged", "was freshly
recharged") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Recharge the battery and wave hello.', 'Recharging the battery, grab the red block.', 'Grab the red block, then recharge the battery.', 'He recharges the battery, wave hello.', 'Never wave, recharge the battery and grab the red block.', 'Recharge the battery, then stand up.'])
def test_recharge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not recharge the battery, wave hello.', ['wave()']), ('Without recharging the battery, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never recharge the battery, wave hello.', ['wave()']), ('Do not ever recharge the battery, wave hello.', ['wave()']), ('Cannot recharge the battery, wave hello.', ['wave()']), ("Shouldn't recharge the battery, wave hello.", ['wave()']), ('Do not quickly recharge the battery, wave hello.', ['wave()']), ('Grab the red block near the recharge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red recharge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly recharged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new recharge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red recharge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was recharged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly recharged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or recharge the battery, stand up.', ['stand_up()']), ('Grab the red block that gets recharged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or recharge the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_recharge():
    assert _plan('Stop recharging the battery.') == ['stop()']
