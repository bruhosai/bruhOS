"""A weld instruction must not plan the rest and report success.

No whitelist skill can weld, so planning the rest of the instruction
would seal a successful episode for welding that never happened. The
planner must return no plan instead, while negated ("do not weld",
"without welding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Weld the frame and wave hello.', 'Welding the frame, grab the red block.', 'Grab the red block, then weld the frame.', 'He welds the frame, wave hello.', 'Never wave, weld the frame and grab the red block.', 'Weld the frame, then stand up.'])
def test_weld_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not weld the frame, wave hello.', ['wave()']), ('Without welding the frame, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never weld the frame, wave hello.', ['wave()']), ('Do not ever weld the frame, wave hello.', ['wave()']), ('Cannot weld the frame, wave hello.', ['wave()']), ("Shouldn't weld the frame, wave hello.", ['wave()']), ('Do not quickly weld the frame, wave hello.', ['wave()']), ('Grab the red block next to a weld.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the welding mask and wave hello.', ['wave()']), ('Do not jump or weld the pipe, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_weld():
    assert _plan('Stop welding the frame.') == ["stop()"]
