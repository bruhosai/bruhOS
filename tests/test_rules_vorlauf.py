"""Vorlauf instruction must not plan the rest and report success.

No whitelist skill can vorlauf, so planning the rest of the instruction
would seal a successful episode for vorlaufing that never happened. The
planner must return no plan instead, while negated ("do not vorlauf",
"without vorlaufing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Vorlauf the mash and wave hello.', 'Vorlaufing the mash, grab the red block.', 'Grab the red block, then vorlauf the mash.', 'He vorlaufs the mash, wave hello.', 'Never wave, vorlauf the mash and grab the red block.', 'Vorlauf the mash, then stand up.', 'After you vorlaufed the mash, wave hello.'])
def test_vorlauf_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not vorlauf the mash, wave hello.', ['wave()']), ('Without vorlaufing the mash, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never vorlauf the mash, wave hello.', ['wave()']), ('Do not ever vorlauf the mash, wave hello.', ['wave()']), ('Cannot vorlauf the mash, wave hello.', ['wave()']), ("Shouldn't vorlauf the mash, wave hello.", ['wave()']), ('Do not quickly vorlauf the mash, wave hello.', ['wave()']), ('Grab the vorlaufed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the vorlaufed mash.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vorlauf():
    assert _plan("Stop vorlaufing the mash.") == ["stop()"]
