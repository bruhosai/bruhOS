"""Transpose instruction must not plan the rest and report success.

No whitelist skill can transpose, so planning the rest of the instruction
would seal a successful episode for transposing that never happened. The
planner must return no plan instead, while negated ("do not transpose",
"without transposing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Transpose the melody and wave hello.', 'Transposing the melody, grab the red block.', 'Grab the red block, then transpose the melody.', 'He transposes the melody, wave hello.', 'Never wave, transpose the melody and grab the red block.', 'Transpose the melody, then stand up.', 'After you transposed the melody, wave hello.'])
def test_transpose_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not transpose the melody, wave hello.', ['wave()']), ('Without transposing the melody, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never transpose the melody, wave hello.', ['wave()']), ('Do not ever transpose the melody, wave hello.', ['wave()']), ('Cannot transpose the melody, wave hello.', ['wave()']), ("Shouldn't transpose the melody, wave hello.", ['wave()']), ('Do not quickly transpose the melody, wave hello.', ['wave()']), ('Grab the transposed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the transpose.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_transpose():
    assert _plan("Stop transposing the melody.") == ["stop()"]
