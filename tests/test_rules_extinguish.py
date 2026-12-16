"""Extinguish instruction must not plan the rest and report success.

No whitelist skill can extinguish, so planning the rest of the instruction
would seal a successful episode for extinguishing that never happened. The
planner must return no plan instead, while negated ("do not extinguish",
"without extinguishing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Extinguish the candle and wave hello.', 'Extinguishing the candle, grab the red block.', 'Grab the red block, then extinguish the candle.', 'He extinguishes the candle, wave hello.', 'Never wave, extinguish the candle and grab the red block.', 'Extinguish the candle, then stand up.'])
def test_extinguish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not extinguish the candle, wave hello.', ['wave()']), ('Without extinguishing the candle, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never extinguish the candle, wave hello.', ['wave()']), ('Do not ever extinguish the candle, wave hello.', ['wave()']), ('Cannot extinguish the candle, wave hello.', ['wave()']), ("Shouldn't extinguish the candle, wave hello.", ['wave()']), ('Do not quickly extinguish the candle, wave hello.', ['wave()']), ('Grab the red block near the extinguish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly extinguished red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_extinguish():
    assert _plan('Stop extinguishing the candle.') == ["stop()"]
