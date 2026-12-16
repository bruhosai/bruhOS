"""Hone instruction must not plan the rest and report success.

No whitelist skill can hone, so planning the rest of the instruction
would seal a successful episode for honing that never happened. The
planner must return no plan instead, while negated ("do not hone",
"without honing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hone the blade and wave hello.', 'Honing the blade, grab the red block.', 'Grab the red block, then hone the blade.', 'He hones the blade, wave hello.', 'Never wave, hone the blade and grab the red block.', 'Hone the blade, then stand up.', 'After you honed the blade, wave hello.'])
def test_hone_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hone the blade, wave hello.', ['wave()']), ('Without honing the blade, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hone the blade, wave hello.', ['wave()']), ('Do not ever hone the blade, wave hello.', ['wave()']), ('Cannot hone the blade, wave hello.', ['wave()']), ("Shouldn't hone the blade, wave hello.", ['wave()']), ('Do not quickly hone the blade, wave hello.', ['wave()']), ('Grab the honed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the hone.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hone():
    assert _plan("Stop honing the blade.") == ["stop()"]
