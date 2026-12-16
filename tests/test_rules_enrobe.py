"""Enrobe instruction must not plan the rest and report success.

No whitelist skill can enrobe, so planning the rest of the instruction
would seal a successful episode for enrobing that never happened. The
planner must return no plan instead, while negated ("do not enrobe",
"without enrobing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Enrobe the truffles and wave hello.', 'Enrobeing the truffles, grab the red block.', 'Grab the red block, then enrobe the truffles.', 'He enrobes the truffles, wave hello.', 'Never wave, enrobe the truffles and grab the red block.', 'Enrobe the truffles, then stand up.', 'After you enrobed the truffles, wave hello.'])
def test_enrobe_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not enrobe the truffles, wave hello.', ['wave()']), ('Without enrobing the truffles, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never enrobe the truffles, wave hello.', ['wave()']), ('Do not ever enrobe the truffles, wave hello.', ['wave()']), ('Cannot enrobe the truffles, wave hello.', ['wave()']), ("Shouldn't enrobe the truffles, wave hello.", ['wave()']), ('Do not quickly enrobe the truffles, wave hello.', ['wave()']), ('Grab the enrobed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the enrobe.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_enrobe():
    assert _plan("Stop enrobing the truffles.") == ["stop()"]
