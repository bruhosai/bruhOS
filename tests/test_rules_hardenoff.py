"""Hardenoff instruction must not plan the rest and report success.

No whitelist skill can hardenoff, so planning the rest of the instruction
would seal a successful episode for hardenoffing that never happened. The
planner must return no plan instead, while negated ("do not hardenoff",
"without hardenoffing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hardenoff the seedlings and wave hello.', 'Hardenoffing the seedlings, grab the red block.', 'Grab the red block, then hardenoff the seedlings.', 'He hardenoffs the seedlings, wave hello.', 'Never wave, hardenoff the seedlings and grab the red block.', 'Hardenoff the seedlings, then stand up.', 'After you hardenoffed the seedlings, wave hello.'])
def test_hardenoff_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hardenoff the seedlings, wave hello.', ['wave()']), ('Without hardenoffing the seedlings, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hardenoff the seedlings, wave hello.', ['wave()']), ('Do not ever hardenoff the seedlings, wave hello.', ['wave()']), ('Cannot hardenoff the seedlings, wave hello.', ['wave()']), ("Shouldn't hardenoff the seedlings, wave hello.", ['wave()']), ('Do not quickly hardenoff the seedlings, wave hello.', ['wave()']), ('Grab the hardenoffed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the hardenoffed seedlings.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hardenoff():
    assert _plan("Stop hardenoffing the seedlings.") == ["stop()"]
