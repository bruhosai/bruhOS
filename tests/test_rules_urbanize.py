"""Urbanize instruction must not plan the rest and report success.

No whitelist skill can urbanize, so planning the rest of the instruction
would seal a successful episode for urbanizing that never happened. The
planner must return no plan instead, while negated ("do not urbanize",
"without urbanizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Urbanize the village and wave hello.', 'Urbanizing the village, grab the red block.', 'Grab the red block, then urbanize the village.', 'He urbanizes the village, wave hello.', 'Never wave, urbanize the village and grab the red block.', 'Urbanize the village, then stand up.', 'After you urbanized the village, wave hello.'])
def test_urbanize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not urbanize the village, wave hello.', ['wave()']), ('Without urbanizing the village, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never urbanize the village, wave hello.', ['wave()']), ('Do not ever urbanize the village, wave hello.', ['wave()']), ('Cannot urbanize the village, wave hello.', ['wave()']), ("Shouldn't urbanize the village, wave hello.", ['wave()']), ('Do not quickly urbanize the village, wave hello.', ['wave()']), ('Grab the urbanized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the urbanize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_urbanize():
    assert _plan("Stop urbanizing the village.") == ["stop()"]
