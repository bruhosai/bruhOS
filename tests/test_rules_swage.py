"""Swage instruction must not plan the rest and report success.

No whitelist skill can swage, so planning the rest of the instruction
would seal a successful episode for swaging that never happened. The
planner must return no plan instead, while negated ("do not swage",
"without swaging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Swage the tube and wave hello.', 'Swaging the tube, grab the red block.', 'Grab the red block, then swage the tube.', 'He swages the tube, wave hello.', 'Never wave, swage the tube and grab the red block.', 'Swage the tube, then stand up.', 'After you swaged the tube, wave hello.'])
def test_swage_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not swage the tube, wave hello.', ['wave()']), ('Without swaging the tube, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never swage the tube, wave hello.', ['wave()']), ('Do not ever swage the tube, wave hello.', ['wave()']), ('Cannot swage the tube, wave hello.', ['wave()']), ("Shouldn't swage the tube, wave hello.", ['wave()']), ('Do not quickly swage the tube, wave hello.', ['wave()']), ('Grab the swaged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the swage.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_swage():
    assert _plan("Stop swaging the tube.") == ["stop()"]
