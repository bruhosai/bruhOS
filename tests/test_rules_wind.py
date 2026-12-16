"""Wind instruction must not plan the rest and report success.

No whitelist skill can wind, so planning the rest of the instruction
would seal a successful episode for winding that never happened. The
planner must return no plan instead, while negated ("do not wind",
"without winding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Wind the yarn and wave hello.', 'Winding the yarn, grab the red block.', 'Grab the red block, then wind the yarn.', 'He winds the yarn, wave hello.', 'Never wave, wind the yarn and grab the red block.', 'Wind the yarn, then stand up.', 'After you wound the yarn, wave hello.'])
def test_wind_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not wind the yarn, wave hello.', ['wave()']), ('Without winding the yarn, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never wind the yarn, wave hello.', ['wave()']), ('Do not ever wind the yarn, wave hello.', ['wave()']), ('Cannot wind the yarn, wave hello.', ['wave()']), ("Shouldn't wind the yarn, wave hello.", ['wave()']), ('Do not quickly wind the yarn, wave hello.', ['wave()']), ('Grab the wound red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the wound yarn.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_wind():
    assert _plan("Stop winding the yarn.") == ["stop()"]
