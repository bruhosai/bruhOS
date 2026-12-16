"""A pump instruction must not plan the rest and report success.

No whitelist skill can pump, so planning the rest of the instruction
would seal a successful episode for pumping that never happened. The
planner must return no plan instead, while negated ("do not pump",
"without pumping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pump the tire and wave hello.', 'Pumping the tire, grab the red block.', 'Grab the red block, then pump the tire.', 'He pumps the tire, wave hello.', 'Never wave, pump the tire and grab the red block.', 'Pump the tire, then stand up.'])
def test_pump_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pump the tire, wave hello.', ['wave()']), ('Without pumping the tire, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pump the tire, wave hello.', ['wave()']), ('Do not ever pump the tire, wave hello.', ['wave()']), ('Cannot pump the tire, wave hello.', ['wave()']), ("Shouldn't pump the tire, wave hello.", ['wave()']), ('Do not quickly pump the tire, wave hello.', ['wave()']), ('Grab the red block next to a pump.', ['walk_toward(target=red_block)', 'grab()']), ('Grab my pump and wave hello.', ['wave()']), ('Do not jump or pump the tyre, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pump():
    assert _plan('Stop pumping the tire.') == ["stop()"]
