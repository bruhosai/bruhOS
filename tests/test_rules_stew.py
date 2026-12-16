"""Stew instruction must not plan the rest and report success.

No whitelist skill can stew, so planning the rest of the instruction
would seal a successful episode for stewing that never happened. The
planner must return no plan instead, while negated ("do not stew",
"without stewing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stew the beef and wave hello.', 'Stewing the beef, grab the red block.', 'Grab the red block, then stew the beef.', 'He stews the beef, wave hello.', 'Never wave, stew the beef and grab the red block.', 'Stew the beef, then stand up.'])
def test_stew_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stew the beef, wave hello.', ['wave()']), ('Without stewing the beef, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stew the beef, wave hello.', ['wave()']), ('Do not ever stew the beef, wave hello.', ['wave()']), ('Cannot stew the beef, wave hello.', ['wave()']), ("Shouldn't stew the beef, wave hello.", ['wave()']), ('Do not quickly stew the beef, wave hello.', ['wave()']), ('Grab the red block near the stew.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the beef stew, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stew():
    assert _plan('Stop stewing the beef.') == ["stop()"]
