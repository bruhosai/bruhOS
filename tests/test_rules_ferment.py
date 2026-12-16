"""Ferment instruction must not plan the rest and report success.

No whitelist skill can ferment, so planning the rest of the instruction
would seal a successful episode for fermenting that never happened. The
planner must return no plan instead, while negated ("do not ferment",
"without fermenting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ferment the cabbage and wave hello.', 'Fermenting the cabbage, grab the red block.', 'Grab the red block, then ferment the cabbage.', 'He ferments the cabbage, wave hello.', 'Never wave, ferment the cabbage and grab the red block.', 'Ferment the cabbage, then stand up.'])
def test_ferment_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ferment the cabbage, wave hello.', ['wave()']), ('Without fermenting the cabbage, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ferment the cabbage, wave hello.', ['wave()']), ('Do not ever ferment the cabbage, wave hello.', ['wave()']), ('Cannot ferment the cabbage, wave hello.', ['wave()']), ("Shouldn't ferment the cabbage, wave hello.", ['wave()']), ('Do not quickly ferment the cabbage, wave hello.', ['wave()']), ('Grab the red block near the ferment.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the fermenting jar, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ferment():
    assert _plan('Stop fermenting the cabbage.') == ["stop()"]
