"""Crack instruction must not plan the rest and report success.

No whitelist skill can crack, so planning the rest of the instruction
would seal a successful episode for cracking that never happened. The
planner must return no plan instead, while negated ("do not crack",
"without cracking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crack the egg and wave hello.', 'Cracking the egg, grab the red block.', 'Grab the red block, then crack the egg.', 'He cracks the egg, wave hello.', 'Never wave, crack the egg and grab the red block.', 'Crack the egg, then stand up.', 'After you cracked the egg, wave hello.'])
def test_crack_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crack the egg, wave hello.', ['wave()']), ('Without cracking the egg, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crack the egg, wave hello.', ['wave()']), ('Do not ever crack the egg, wave hello.', ['wave()']), ('Cannot crack the egg, wave hello.', ['wave()']), ("Shouldn't crack the egg, wave hello.", ['wave()']), ('Do not quickly crack the egg, wave hello.', ['wave()']), ('Grab the crack red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the cracked red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crack():
    assert _plan("Stop cracking the egg.") == ["stop()"]
