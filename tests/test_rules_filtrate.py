"""Filtrate instruction must not plan the rest and report success.

No whitelist skill can filtrate, so planning the rest of the instruction
would seal a successful episode for filtrating that never happened. The
planner must return no plan instead, while negated ("do not filtrate",
"without filtrating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Filtrate the liquid and wave hello.', 'Filtrating the liquid, grab the red block.', 'Grab the red block, then filtrate the liquid.', 'He filtrates the liquid, wave hello.', 'Never wave, filtrate the liquid and grab the red block.', 'Filtrate the liquid, then stand up.', 'After you filtrated the liquid, wave hello.'])
def test_filtrate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not filtrate the liquid, wave hello.', ['wave()']), ('Without filtrating the liquid, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never filtrate the liquid, wave hello.', ['wave()']), ('Do not ever filtrate the liquid, wave hello.', ['wave()']), ('Cannot filtrate the liquid, wave hello.', ['wave()']), ("Shouldn't filtrate the liquid, wave hello.", ['wave()']), ('Do not quickly filtrate the liquid, wave hello.', ['wave()']), ('Grab the filtrated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the filtrate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_filtrate():
    assert _plan("Stop filtrating the liquid.") == ["stop()"]
