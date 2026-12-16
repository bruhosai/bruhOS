"""A spray instruction must not plan the rest and report success.

No whitelist skill can spray, so planning the rest of the instruction
would seal a successful episode for spraying that never happened. The
planner must return no plan instead, while negated ("do not spray",
"without spraying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Spray the plant and wave hello.', 'Spraying the plant, grab the red block.', 'Grab the red block, then spray the plant.', 'He sprays the plant, wave hello.', 'Never wave, spray the plant and grab the red block.', 'Spray the plant, then stand up.'])
def test_spray_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not spray the plant, wave hello.', ['wave()']), ('Without spraying the plant, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never spray the plant, wave hello.', ['wave()']), ('Do not ever spray the plant, wave hello.', ['wave()']), ('Cannot spray the plant, wave hello.', ['wave()']), ("Shouldn't spray the plant, wave hello.", ['wave()']), ('Do not quickly spray the plant, wave hello.', ['wave()']), ('Wave hello next to the spray.', ['wave()']), ('Grab my spray bottle and wave hello.', ['wave()']), ('Do not jump or spray the plant, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_spray():
    assert _plan('Stop spraying the plant.') == ["stop()"]
