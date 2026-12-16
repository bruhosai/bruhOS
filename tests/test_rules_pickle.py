"""Pickle instruction must not plan the rest and report success.

No whitelist skill can pickle, so planning the rest of the instruction
would seal a successful episode for pickling that never happened. The
planner must return no plan instead, while negated ("do not pickle",
"without pickling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pickle the cucumber and wave hello.', 'Pickling the cucumber, grab the red block.', 'Grab the red block, then pickle the cucumber.', 'He pickles the cucumber, wave hello.', 'Never wave, pickle the cucumber and grab the red block.', 'Pickle the cucumber, then stand up.'])
def test_pickle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pickle the cucumber, wave hello.', ['wave()']), ('Without pickling the cucumber, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pickle the cucumber, wave hello.', ['wave()']), ('Do not ever pickle the cucumber, wave hello.', ['wave()']), ('Cannot pickle the cucumber, wave hello.', ['wave()']), ("Shouldn't pickle the cucumber, wave hello.", ['wave()']), ('Do not quickly pickle the cucumber, wave hello.', ['wave()']), ('Grab the red block near the pickle.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the dill pickle, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pickle():
    assert _plan('Stop pickling the cucumber.') == ["stop()"]
