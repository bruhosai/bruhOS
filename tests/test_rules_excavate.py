"""Excavate instruction must not plan the rest and report success.

No whitelist skill can excavate, so planning the rest of the instruction
would seal a successful episode for excavating that never happened. The
planner must return no plan instead, while negated ("do not excavate",
"without excavating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Excavate the trench and wave hello.', 'Excavating the trench, grab the red block.', 'Grab the red block, then excavate the trench.', 'He excavates the trench, wave hello.', 'Never wave, excavate the trench and grab the red block.', 'Excavate the trench, then stand up.'])
def test_excavate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not excavate the trench, wave hello.', ['wave()']), ('Without excavating the trench, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never excavate the trench, wave hello.', ['wave()']), ('Do not ever excavate the trench, wave hello.', ['wave()']), ('Cannot excavate the trench, wave hello.', ['wave()']), ("Shouldn't excavate the trench, wave hello.", ['wave()']), ('Do not quickly excavate the trench, wave hello.', ['wave()']), ('Grab the red block near the excavate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red excavate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_excavate():
    assert _plan('Stop excavating the trench.') == ["stop()"]
