"""Nationalize instruction must not plan the rest and report success.

No whitelist skill can nationalize, so planning the rest of the instruction
would seal a successful episode for nationalizing that never happened. The
planner must return no plan instead, while negated ("do not nationalize",
"without nationalizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Nationalize the industry and wave hello.', 'Nationalizing the industry, grab the red block.', 'Grab the red block, then nationalize the industry.', 'He nationalizes the industry, wave hello.', 'Never wave, nationalize the industry and grab the red block.', 'Nationalize the industry, then stand up.', 'After you nationalized the industry, wave hello.'])
def test_nationalize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not nationalize the industry, wave hello.', ['wave()']), ('Without nationalizing the industry, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never nationalize the industry, wave hello.', ['wave()']), ('Do not ever nationalize the industry, wave hello.', ['wave()']), ('Cannot nationalize the industry, wave hello.', ['wave()']), ("Shouldn't nationalize the industry, wave hello.", ['wave()']), ('Do not quickly nationalize the industry, wave hello.', ['wave()']), ('Grab the nationalized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the nationalize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_nationalize():
    assert _plan("Stop nationalizing the industry.") == ["stop()"]
