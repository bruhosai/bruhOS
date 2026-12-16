"""Steam instruction must not plan the rest and report success.

No whitelist skill can steam, so planning the rest of the instruction
would seal a successful episode for steaming that never happened. The
planner must return no plan instead, while negated ("do not steam",
"without steaming") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Steam the vegetables and wave hello.', 'Steaming the vegetables, grab the red block.', 'Grab the red block, then steam the vegetables.', 'He steams the vegetables, wave hello.', 'Never wave, steam the vegetables and grab the red block.', 'Steam the vegetables, then stand up.'])
def test_steam_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not steam the vegetables, wave hello.', ['wave()']), ('Without steaming the vegetables, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never steam the vegetables, wave hello.', ['wave()']), ('Do not ever steam the vegetables, wave hello.', ['wave()']), ('Cannot steam the vegetables, wave hello.', ['wave()']), ("Shouldn't steam the vegetables, wave hello.", ['wave()']), ('Do not quickly steam the vegetables, wave hello.', ['wave()']), ('Grab the steam red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the hot steam red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_steam():
    assert _plan('Stop steaming the vegetables.') == ["stop()"]
