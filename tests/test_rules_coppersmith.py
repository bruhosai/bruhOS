"""Coppersmith instruction must not plan the rest and report success.

No whitelist skill can coppersmith, so planning the rest of the instruction
would seal a successful episode for coppersmithing that never happened. The
planner must return no plan instead, while negated ("do not coppersmith",
"without coppersmithing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Coppersmith the kettle and wave hello.', 'Coppersmithing the kettle, grab the red block.', 'Grab the red block, then coppersmith the kettle.', 'He coppersmiths the kettle, wave hello.', 'Never wave, coppersmith the kettle and grab the red block.', 'Coppersmith the kettle, then stand up.', 'After you coppersmithed the kettle, wave hello.'])
def test_coppersmith_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not coppersmith the kettle, wave hello.', ['wave()']), ('Without coppersmithing the kettle, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never coppersmith the kettle, wave hello.', ['wave()']), ('Do not ever coppersmith the kettle, wave hello.', ['wave()']), ('Cannot coppersmith the kettle, wave hello.', ['wave()']), ("Shouldn't coppersmith the kettle, wave hello.", ['wave()']), ('Do not quickly coppersmith the kettle, wave hello.', ['wave()']), ('Grab the coppersmithed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the coppersmithed kettle.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_coppersmith():
    assert _plan("Stop coppersmithing the kettle.") == ["stop()"]
