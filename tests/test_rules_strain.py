"""Strain instruction must not plan the rest and report success.

No whitelist skill can strain, so planning the rest of the instruction
would seal a successful episode for straining that never happened. The
planner must return no plan instead, while negated ("do not strain",
"without straining") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Strain the pasta and wave hello.', 'Straining the pasta, grab the red block.', 'Grab the red block, then strain the pasta.', 'He strains the pasta, wave hello.', 'Never wave, strain the pasta and grab the red block.', 'Strain the pasta, then stand up.'])
def test_strain_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not strain the pasta, wave hello.', ['wave()']), ('Without straining the pasta, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never strain the pasta, wave hello.', ['wave()']), ('Do not ever strain the pasta, wave hello.', ['wave()']), ('Cannot strain the pasta, wave hello.', ['wave()']), ("Shouldn't strain the pasta, wave hello.", ['wave()']), ('Do not quickly strain the pasta, wave hello.', ['wave()']), ('Grab the red block near the strain bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_strain():
    assert _plan('Stop straining the pasta.') == ["stop()"]
