"""Alphabetize instruction must not plan the rest and report success.

No whitelist skill can alphabetize, so planning the rest of the instruction
would seal a successful episode for alphabetizing that never happened. The
planner must return no plan instead, while negated ("do not alphabetize",
"without alphabetizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Alphabetize the cards and wave hello.', 'Alphabetizeing the cards, grab the red block.', 'Grab the red block, then alphabetize the cards.', 'He alphabetizes the cards, wave hello.', 'Never wave, alphabetize the cards and grab the red block.', 'Alphabetize the cards, then stand up.', 'After you alphabetized the cards, wave hello.'])
def test_alphabetize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not alphabetize the cards, wave hello.', ['wave()']), ('Without alphabetizing the cards, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never alphabetize the cards, wave hello.', ['wave()']), ('Do not ever alphabetize the cards, wave hello.', ['wave()']), ('Cannot alphabetize the cards, wave hello.', ['wave()']), ("Shouldn't alphabetize the cards, wave hello.", ['wave()']), ('Do not quickly alphabetize the cards, wave hello.', ['wave()']), ('Grab the alphabetized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the alphabetize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_alphabetize():
    assert _plan("Stop alphabetizing the cards.") == ["stop()"]
