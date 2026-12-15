"""Louver instruction must not plan the rest and report success.

No whitelist skill can louver, so planning the rest of the instruction
would seal a successful episode for louvering that never happened. The
planner must return no plan instead, while negated ("do not louver",
"without louvering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Louver the panel and wave hello.', 'Louvering the panel, grab the red block.', 'Grab the red block, then louver the panel.', 'He louvers the panel, wave hello.', 'Never wave, louver the panel and grab the red block.', 'Louver the panel, then stand up.', 'After you louvered the panel, wave hello.'])
def test_louver_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not louver the panel, wave hello.', ['wave()']), ('Without louvering the panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never louver the panel, wave hello.', ['wave()']), ('Do not ever louver the panel, wave hello.', ['wave()']), ('Cannot louver the panel, wave hello.', ['wave()']), ("Shouldn't louver the panel, wave hello.", ['wave()']), ('Do not quickly louver the panel, wave hello.', ['wave()']), ('Grab the louvered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the louvered panel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_louver():
    assert _plan("Stop louvering the panel.") == ["stop()"]
