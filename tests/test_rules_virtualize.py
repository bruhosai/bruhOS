"""Virtualize instruction must not plan the rest and report success.

No whitelist skill can virtualize, so planning the rest of the instruction
would seal a successful episode for virtualizing that never happened. The
planner must return no plan instead, while negated ("do not virtualize",
"without virtualizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Virtualize the server and wave hello.', 'Virtualizing the server, grab the red block.', 'Grab the red block, then virtualize the server.', 'He virtualizes the server, wave hello.', 'Never wave, virtualize the server and grab the red block.', 'Virtualize the server, then stand up.', 'After you virtualized the server, wave hello.'])
def test_virtualize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not virtualize the server, wave hello.', ['wave()']), ('Without virtualizing the server, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never virtualize the server, wave hello.', ['wave()']), ('Do not ever virtualize the server, wave hello.', ['wave()']), ('Cannot virtualize the server, wave hello.', ['wave()']), ("Shouldn't virtualize the server, wave hello.", ['wave()']), ('Do not quickly virtualize the server, wave hello.', ['wave()']), ('Grab the virtualized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the virtualize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_virtualize():
    assert _plan("Stop virtualizing the server.") == ["stop()"]
