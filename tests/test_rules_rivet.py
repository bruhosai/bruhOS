"""Rivet instruction must not plan the rest and report success.

No whitelist skill can rivet, so planning the rest of the instruction
would seal a successful episode for riveting that never happened. The
planner must return no plan instead, while negated ("do not rivet",
"without riveting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rivet the panels and wave hello.', 'Riveting the panels, grab the red block.', 'Grab the red block, then rivet the panels.', 'He rivets the panels, wave hello.', 'Never wave, rivet the panels and grab the red block.', 'Rivet the panels, then stand up.', 'After you riveted the panels, wave hello.'])
def test_rivet_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rivet the panels, wave hello.', ['wave()']), ('Without riveting the panels, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rivet the panels, wave hello.', ['wave()']), ('Do not ever rivet the panels, wave hello.', ['wave()']), ('Cannot rivet the panels, wave hello.', ['wave()']), ("Shouldn't rivet the panels, wave hello.", ['wave()']), ('Do not quickly rivet the panels, wave hello.', ['wave()']), ('Grab the riveted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the rivet.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rivet():
    assert _plan("Stop riveting the panels.") == ["stop()"]
