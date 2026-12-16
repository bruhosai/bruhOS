"""Infuse instruction must not plan the rest and report success.

No whitelist skill can infuse, so planning the rest of the instruction
would seal a successful episode for infusing that never happened. The
planner must return no plan instead, while negated ("do not infuse",
"without infusing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Infuse the tea and wave hello.', 'Infusing the tea, grab the red block.', 'Grab the red block, then infuse the tea.', 'He infuses the tea, wave hello.', 'Never wave, infuse the tea and grab the red block.', 'Infuse the tea, then stand up.'])
def test_infuse_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not infuse the tea, wave hello.', ['wave()']), ('Without infusing the tea, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never infuse the tea, wave hello.', ['wave()']), ('Do not ever infuse the tea, wave hello.', ['wave()']), ('Cannot infuse the tea, wave hello.', ['wave()']), ("Shouldn't infuse the tea, wave hello.", ['wave()']), ('Do not quickly infuse the tea, wave hello.', ['wave()']), ('Grab the red block near the infuse bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_infuse():
    assert _plan('Stop infusing the tea.') == ["stop()"]
