"""Hem instruction must not plan the rest and report success.

No whitelist skill can hem, so planning the rest of the instruction
would seal a successful episode for hemming that never happened. The
planner must return no plan instead, while negated ("do not hem",
"without hemming") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hem the skirt and wave hello.', 'Hemming the skirt, grab the red block.', 'Grab the red block, then hem the skirt.', 'He hems the skirt, wave hello.', 'Never wave, hem the skirt and grab the red block.', 'Hem the skirt, then stand up.'])
def test_hem_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hem the skirt, wave hello.', ['wave()']), ('Without hemming the skirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hem the skirt, wave hello.', ['wave()']), ('Do not ever hem the skirt, wave hello.', ['wave()']), ('Cannot hem the skirt, wave hello.', ['wave()']), ("Shouldn't hem the skirt, wave hello.", ['wave()']), ('Do not quickly hem the skirt, wave hello.', ['wave()']), ('Grab the red block near the hem.', ['walk_toward(target=red_block)', 'grab()']), ('Hem and haw, then wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hem():
    assert _plan('Stop hemming the skirt.') == ["stop()"]
