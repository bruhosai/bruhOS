"""A charge instruction must not plan the rest and report success.

No whitelist skill can charge, so planning the rest of the instruction
would seal a successful episode for charging that never happened. The
planner must return no plan instead, while negated ("do not charge",
"without charging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Charge the battery and wave hello.', 'Charging the battery, grab the red block.', 'Grab the red block, then charge the battery.', 'He charges the battery, wave hello.', 'Never wave, charge the battery and grab the red block.', 'Charge the battery, then stand up.'])
def test_charge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not charge the battery, wave hello.', ['wave()']), ('Without charging the battery, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never charge the battery, wave hello.', ['wave()']), ('Do not ever charge the battery, wave hello.', ['wave()']), ('Cannot charge the battery, wave hello.', ['wave()']), ("Shouldn't charge the battery, wave hello.", ['wave()']), ('Do not quickly charge the battery, wave hello.', ['wave()']), ('Wave hello next to the charge.', ['wave()']), ('Grab the charging cable and wave hello.', ['wave()']), ('Do not jump or charge the phone, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_charge():
    assert _plan('Stop charging the battery.') == ["stop()"]
