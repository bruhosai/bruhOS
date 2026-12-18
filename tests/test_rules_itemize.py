"""Itemize instruction must not plan the rest and report success.

No whitelist skill can itemize, so planning the rest of the instruction
would seal a successful episode for itemizing that never happened. The
planner must return no plan instead, while negated ("do not itemize",
"without itemizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Itemize the expenses and wave hello.', 'Itemizing the expenses, grab the red block.', 'Grab the red block, then itemize the expenses.', 'He itemizes the expenses, wave hello.', 'Never wave, itemize the expenses and grab the red block.', 'Itemize the expenses, then stand up.', 'After you itemized the expenses, wave hello.'])
def test_itemize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not itemize the expenses, wave hello.', ['wave()']), ('Without itemizing the expenses, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never itemize the expenses, wave hello.', ['wave()']), ('Do not ever itemize the expenses, wave hello.', ['wave()']), ('Cannot itemize the expenses, wave hello.', ['wave()']), ("Shouldn't itemize the expenses, wave hello.", ['wave()']), ('Do not quickly itemize the expenses, wave hello.', ['wave()']), ('Grab the itemized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the itemize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_itemize():
    assert _plan("Stop itemizing the expenses.") == ["stop()"]
