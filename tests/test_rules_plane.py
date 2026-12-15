"""Plane instruction must not plan the rest and report success.

No whitelist skill can plane, so planning the rest of the instruction
would seal a successful episode for planing that never happened. The
planner must return no plan instead, while negated ("do not plane",
"without planing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Plane the board and wave hello.', 'Planing the board, grab the red block.', 'Grab the red block, then plane the board.', 'He planes the board, wave hello.', 'Never wave, plane the board and grab the red block.', 'Plane the board, then stand up.', 'After you planed the board, wave hello.'])
def test_plane_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not plane the board, wave hello.', ['wave()']), ('Without planing the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never plane the board, wave hello.', ['wave()']), ('Do not ever plane the board, wave hello.', ['wave()']), ('Cannot plane the board, wave hello.', ['wave()']), ("Shouldn't plane the board, wave hello.", ['wave()']), ('Do not quickly plane the board, wave hello.', ['wave()']), ('Grab the planed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the plane.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_plane():
    assert _plan("Stop planing the board.") == ["stop()"]
