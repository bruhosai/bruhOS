"""Amplify instruction must not plan the rest and report success.

No whitelist skill can amplify, so planning the rest of the instruction
would seal a successful episode for amplifying that never happened. The
planner must return no plan instead, while negated ("do not amplify",
"without amplifying") and noun/adjective uses -- including modified ones
("the red amplify bin", "the freshly amplified red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Amplify the signal and wave hello.', 'Amplifying the signal, grab the red block.', 'Grab the red block, then amplify the signal.', 'He amplifies the signal, wave hello.', 'Never wave, amplify the signal and grab the red block.', 'Amplify the signal, then stand up.'])
def test_amplify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not amplify the signal, wave hello.', ['wave()']), ('Without amplifying the signal, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never amplify the signal, wave hello.', ['wave()']), ('Do not ever amplify the signal, wave hello.', ['wave()']), ('Cannot amplify the signal, wave hello.', ['wave()']), ("Shouldn't amplify the signal, wave hello.", ['wave()']), ('Do not quickly amplify the signal, wave hello.', ['wave()']), ('Grab the red block near the amplify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red amplify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly amplified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was amplified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly amplified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new amplify bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_amplify():
    assert _plan('Stop amplifying the signal.') == ['stop()']
