"""Inhale instruction must not plan the rest and report success.

No whitelist skill can inhale, so planning the rest of the instruction
would seal a successful episode for inhaling that never happened. The
planner must return no plan instead, while negated ("do not inhale",
"without inhaling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Inhale the steam and wave hello.', 'Inhaling the steam, grab the red block.', 'Grab the red block, then inhale the steam.', 'He inhales the steam, wave hello.', 'Never wave, inhale the steam and grab the red block.', 'Inhale the steam, then stand up.'])
def test_inhale_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not inhale the steam, wave hello.', ['wave()']), ('Without inhaling the steam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never inhale the steam, wave hello.', ['wave()']), ('Do not ever inhale the steam, wave hello.', ['wave()']), ('Cannot inhale the steam, wave hello.', ['wave()']), ("Shouldn't inhale the steam, wave hello.", ['wave()']), ('Do not quickly inhale the steam, wave hello.', ['wave()']), ('Grab the red block near the inhale bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly inhaled red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_inhale():
    assert _plan('Stop inhaling the steam.') == ["stop()"]
