"""Swirl instruction must not plan the rest and report success.

No whitelist skill can swirl, so planning the rest of the instruction
would seal a successful episode for swirling that never happened. The
planner must return no plan instead, while negated ("do not swirl",
"without swirling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Swirl the wine and wave hello.', 'Swirling the wine, grab the red block.', 'Grab the red block, then swirl the wine.', 'He swirls the wine, wave hello.', 'Never wave, swirl the wine and grab the red block.', 'Swirl the wine, then stand up.'])
def test_swirl_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not swirl the wine, wave hello.', ['wave()']), ('Without swirling the wine, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never swirl the wine, wave hello.', ['wave()']), ('Do not ever swirl the wine, wave hello.', ['wave()']), ('Cannot swirl the wine, wave hello.', ['wave()']), ("Shouldn't swirl the wine, wave hello.", ['wave()']), ('Do not quickly swirl the wine, wave hello.', ['wave()']), ('Grab the red block near the swirl bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_swirl():
    assert _plan('Stop swirling the wine.') == ["stop()"]
