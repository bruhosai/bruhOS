"""Broadcast instruction must not plan the rest and report success.

No whitelist skill can broadcast, so planning the rest of the instruction
would seal a successful episode for broadcasting that never happened. The
planner must return no plan instead, while negated ("do not broadcast",
"without broadcasting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Broadcast the message and wave hello.', 'Broadcasting the message, grab the red block.', 'Grab the red block, then broadcast the message.', 'He broadcasts the message, wave hello.', 'Never wave, broadcast the message and grab the red block.', 'Broadcast the message, then stand up.'])
def test_broadcast_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not broadcast the message, wave hello.', ['wave()']), ('Without broadcasting the message, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never broadcast the message, wave hello.', ['wave()']), ('Do not ever broadcast the message, wave hello.', ['wave()']), ('Cannot broadcast the message, wave hello.', ['wave()']), ("Shouldn't broadcast the message, wave hello.", ['wave()']), ('Do not quickly broadcast the message, wave hello.', ['wave()']), ('Grab the red block near the broadcast bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red broadcast bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_broadcast():
    assert _plan('Stop broadcasting the message.') == ["stop()"]
