"""Goldsmith instruction must not plan the rest and report success.

No whitelist skill can goldsmith, so planning the rest of the instruction
would seal a successful episode for goldsmithing that never happened. The
planner must return no plan instead, while negated ("do not goldsmith",
"without goldsmithing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Goldsmith the ring and wave hello.', 'Goldsmithing the ring, grab the red block.', 'Grab the red block, then goldsmith the ring.', 'He goldsmiths the ring, wave hello.', 'Never wave, goldsmith the ring and grab the red block.', 'Goldsmith the ring, then stand up.', 'After you goldsmithed the ring, wave hello.'])
def test_goldsmith_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not goldsmith the ring, wave hello.', ['wave()']), ('Without goldsmithing the ring, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never goldsmith the ring, wave hello.', ['wave()']), ('Do not ever goldsmith the ring, wave hello.', ['wave()']), ('Cannot goldsmith the ring, wave hello.', ['wave()']), ("Shouldn't goldsmith the ring, wave hello.", ['wave()']), ('Do not quickly goldsmith the ring, wave hello.', ['wave()']), ('Grab the goldsmithed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the goldsmithed ring.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_goldsmith():
    assert _plan("Stop goldsmithing the ring.") == ["stop()"]
