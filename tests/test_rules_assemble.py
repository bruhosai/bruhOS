"""Assemble instruction must not plan the rest and report success.

No whitelist skill can assemble, so planning the rest of the instruction
would seal a successful episode for assembling that never happened. The
planner must return no plan instead, while negated ("do not assemble",
"without assembling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Assemble the chair and wave hello.', 'Assembling the chair, grab the red block.', 'Grab the red block, then assemble the chair.', 'He assembles the chair, wave hello.', 'Never wave, assemble the chair and grab the red block.', 'Assemble the chair, then stand up.'])
def test_assemble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not assemble the chair, wave hello.', ['wave()']), ('Without assembling the chair, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never assemble the chair, wave hello.', ['wave()']), ('Do not ever assemble the chair, wave hello.', ['wave()']), ('Cannot assemble the chair, wave hello.', ['wave()']), ("Shouldn't assemble the chair, wave hello.", ['wave()']), ('Do not quickly assemble the chair, wave hello.', ['wave()']), ('Grab the red block near the assemble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red assemble bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_assemble():
    assert _plan('Stop assembling the chair.') == ["stop()"]
