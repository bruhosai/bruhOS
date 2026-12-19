"""Industrialize instruction must not plan the rest and report success.

No whitelist skill can industrialize, so planning the rest of the instruction
would seal a successful episode for industrializing that never happened. The
planner must return no plan instead, while negated ("do not industrialize",
"without industrializing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Industrialize the plant and wave hello.', 'Industrializing the plant, grab the red block.', 'Grab the red block, then industrialize the plant.', 'He industrializes the plant, wave hello.', 'Never wave, industrialize the plant and grab the red block.', 'Industrialize the plant, then stand up.', 'After you industrialized the plant, wave hello.'])
def test_industrialize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not industrialize the plant, wave hello.', ['wave()']), ('Without industrializing the plant, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never industrialize the plant, wave hello.', ['wave()']), ('Do not ever industrialize the plant, wave hello.', ['wave()']), ('Cannot industrialize the plant, wave hello.', ['wave()']), ("Shouldn't industrialize the plant, wave hello.", ['wave()']), ('Do not quickly industrialize the plant, wave hello.', ['wave()']), ('Grab the industrialized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the industrialize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_industrialize():
    assert _plan("Stop industrializing the plant.") == ["stop()"]
