"""Fettle instruction must not plan the rest and report success.

No whitelist skill can fettle, so planning the rest of the instruction
would seal a successful episode for fettling that never happened. The
planner must return no plan instead, while negated ("do not fettle",
"without fettling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fettle the casting and wave hello.', 'Fettling the casting, grab the red block.', 'Grab the red block, then fettle the casting.', 'He fettles the casting, wave hello.', 'Never wave, fettle the casting and grab the red block.', 'Fettle the casting, then stand up.', 'After you fettled the casting, wave hello.'])
def test_fettle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fettle the casting, wave hello.', ['wave()']), ('Without fettling the casting, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fettle the casting, wave hello.', ['wave()']), ('Do not ever fettle the casting, wave hello.', ['wave()']), ('Cannot fettle the casting, wave hello.', ['wave()']), ("Shouldn't fettle the casting, wave hello.", ['wave()']), ('Do not quickly fettle the casting, wave hello.', ['wave()']), ('Grab the fettled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the fettled casting.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fettle():
    assert _plan("Stop fettling the casting.") == ["stop()"]
