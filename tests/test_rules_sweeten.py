"""Sweeten instruction must not plan the rest and report success.

No whitelist skill can sweeten, so planning the rest of the instruction
would seal a successful episode for sweetening that never happened. The
planner must return no plan instead, while negated ("do not sweeten",
"without sweetening") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sweeten the tea and wave hello.', 'Sweetening the tea, grab the red block.', 'Grab the red block, then sweeten the tea.', 'He sweetens the tea, wave hello.', 'Never wave, sweeten the tea and grab the red block.', 'Sweeten the tea, then stand up.'])
def test_sweeten_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sweeten the tea, wave hello.', ['wave()']), ('Without sweetening the tea, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sweeten the tea, wave hello.', ['wave()']), ('Do not ever sweeten the tea, wave hello.', ['wave()']), ('Cannot sweeten the tea, wave hello.', ['wave()']), ("Shouldn't sweeten the tea, wave hello.", ['wave()']), ('Do not quickly sweeten the tea, wave hello.', ['wave()']), ('Grab the red block near the sweeten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sweeten bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sweeten():
    assert _plan('Stop sweetening the tea.') == ["stop()"]
