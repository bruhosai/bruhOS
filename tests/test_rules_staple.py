"""Staple instruction must not plan the rest and report success.

No whitelist skill can staple, so planning the rest of the instruction
would seal a successful episode for stapling that never happened. The
planner must return no plan instead, while negated ("do not staple",
"without stapling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Staple the papers and wave hello.', 'Stapling the papers, grab the red block.', 'Grab the red block, then staple the papers.', 'He staples the papers, wave hello.', 'Never wave, staple the papers and grab the red block.', 'Staple the papers, then stand up.'])
def test_staple_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not staple the papers, wave hello.', ['wave()']), ('Without stapling the papers, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never staple the papers, wave hello.', ['wave()']), ('Do not ever staple the papers, wave hello.', ['wave()']), ('Cannot staple the papers, wave hello.', ['wave()']), ("Shouldn't staple the papers, wave hello.", ['wave()']), ('Do not quickly staple the papers, wave hello.', ['wave()']), ('Grab the staple red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the metal staple red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_staple():
    assert _plan('Stop stapling the papers.') == ["stop()"]
