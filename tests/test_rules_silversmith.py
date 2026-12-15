"""Silversmith instruction must not plan the rest and report success.

No whitelist skill can silversmith, so planning the rest of the instruction
would seal a successful episode for silversmithing that never happened. The
planner must return no plan instead, while negated ("do not silversmith",
"without silversmithing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Silversmith the cup and wave hello.', 'Silversmithing the cup, grab the red block.', 'Grab the red block, then silversmith the cup.', 'He silversmiths the cup, wave hello.', 'Never wave, silversmith the cup and grab the red block.', 'Silversmith the cup, then stand up.', 'After you silversmithed the cup, wave hello.'])
def test_silversmith_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not silversmith the cup, wave hello.', ['wave()']), ('Without silversmithing the cup, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never silversmith the cup, wave hello.', ['wave()']), ('Do not ever silversmith the cup, wave hello.', ['wave()']), ('Cannot silversmith the cup, wave hello.', ['wave()']), ("Shouldn't silversmith the cup, wave hello.", ['wave()']), ('Do not quickly silversmith the cup, wave hello.', ['wave()']), ('Grab the silversmithed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the silversmithed cup.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_silversmith():
    assert _plan("Stop silversmithing the cup.") == ["stop()"]
