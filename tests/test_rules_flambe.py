"""Flambe instruction must not plan the rest and report success.

No whitelist skill can flambe, so planning the rest of the instruction
would seal a successful episode for flambeing that never happened. The
planner must return no plan instead, while negated ("do not flambe",
"without flambeing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flambe the bananas and wave hello.', 'Flambeing the bananas, grab the red block.', 'Grab the red block, then flambe the bananas.', 'He flambes the bananas, wave hello.', 'Never wave, flambe the bananas and grab the red block.', 'Flambe the bananas, then stand up.', 'After you flambeed the bananas, wave hello.'])
def test_flambe_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flambe the bananas, wave hello.', ['wave()']), ('Without flambeing the bananas, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flambe the bananas, wave hello.', ['wave()']), ('Do not ever flambe the bananas, wave hello.', ['wave()']), ('Cannot flambe the bananas, wave hello.', ['wave()']), ("Shouldn't flambe the bananas, wave hello.", ['wave()']), ('Do not quickly flambe the bananas, wave hello.', ['wave()']), ('Grab the flambeed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the flambeed red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flambe():
    assert _plan("Stop flambeing the bananas.") == ["stop()"]
