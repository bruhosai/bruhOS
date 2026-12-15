"""Coldcrash instruction must not plan the rest and report success.

No whitelist skill can coldcrash, so planning the rest of the instruction
would seal a successful episode for coldcrashing that never happened. The
planner must return no plan instead, while negated ("do not coldcrash",
"without coldcrashing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Coldcrash the server and wave hello.', 'Coldcrashing the server, grab the red block.', 'Grab the red block, then coldcrash the server.', 'He coldcrashes the server, wave hello.', 'Never wave, coldcrash the server and grab the red block.', 'Coldcrash the server, then stand up.', 'After you coldcrashed the server, wave hello.'])
def test_coldcrash_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not coldcrash the server, wave hello.', ['wave()']), ('Without coldcrashing the server, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never coldcrash the server, wave hello.', ['wave()']), ('Do not ever coldcrash the server, wave hello.', ['wave()']), ('Cannot coldcrash the server, wave hello.', ['wave()']), ("Shouldn't coldcrash the server, wave hello.", ['wave()']), ('Do not quickly coldcrash the server, wave hello.', ['wave()']), ('Grab the coldcrashed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the coldcrash.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_coldcrash():
    assert _plan("Stop coldcrashing the server.") == ["stop()"]
