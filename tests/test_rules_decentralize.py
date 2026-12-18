"""Decentralize instruction must not plan the rest and report success.

No whitelist skill can decentralize, so planning the rest of the instruction
would seal a successful episode for decentralizing that never happened. The
planner must return no plan instead, while negated ("do not decentralize",
"without decentralizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Decentralize the network and wave hello.', 'Decentralizing the network, grab the red block.', 'Grab the red block, then decentralize the network.', 'He decentralizes the network, wave hello.', 'Never wave, decentralize the network and grab the red block.', 'Decentralize the network, then stand up.', 'After you decentralized the network, wave hello.'])
def test_decentralize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not decentralize the network, wave hello.', ['wave()']), ('Without decentralizing the network, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never decentralize the network, wave hello.', ['wave()']), ('Do not ever decentralize the network, wave hello.', ['wave()']), ('Cannot decentralize the network, wave hello.', ['wave()']), ("Shouldn't decentralize the network, wave hello.", ['wave()']), ('Do not quickly decentralize the network, wave hello.', ['wave()']), ('Grab the decentralized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the decentralize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_decentralize():
    assert _plan("Stop decentralizing the network.") == ["stop()"]
