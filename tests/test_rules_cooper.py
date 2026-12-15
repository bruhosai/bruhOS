"""Cooper instruction must not plan the rest and report success.

No whitelist skill can cooper, so planning the rest of the instruction
would seal a successful episode for coopering that never happened. The
planner must return no plan instead, while negated ("do not cooper",
"without coopering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cooper the barrel and wave hello.', 'Coopering the barrel, grab the red block.', 'Grab the red block, then cooper the barrel.', 'He coopers the barrel, wave hello.', 'Never wave, cooper the barrel and grab the red block.', 'Cooper the barrel, then stand up.', 'After you coopered the barrel, wave hello.'])
def test_cooper_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cooper the barrel, wave hello.', ['wave()']), ('Without coopering the barrel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cooper the barrel, wave hello.', ['wave()']), ('Do not ever cooper the barrel, wave hello.', ['wave()']), ('Cannot cooper the barrel, wave hello.', ['wave()']), ("Shouldn't cooper the barrel, wave hello.", ['wave()']), ('Do not quickly cooper the barrel, wave hello.', ['wave()']), ('Grab the coopered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the coopered barrel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cooper():
    assert _plan("Stop coopering the barrel.") == ["stop()"]
