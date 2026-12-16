"""Braise instruction must not plan the rest and report success.

No whitelist skill can braise, so planning the rest of the instruction
would seal a successful episode for braising that never happened. The
planner must return no plan instead, while negated ("do not braise",
"without braising") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Braise the beef and wave hello.', 'Braising the beef, grab the red block.', 'Grab the red block, then braise the beef.', 'He braises the beef, wave hello.', 'Never wave, braise the beef and grab the red block.', 'Braise the beef, then stand up.'])
def test_braise_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not braise the beef, wave hello.', ['wave()']), ('Without braising the beef, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never braise the beef, wave hello.', ['wave()']), ('Do not ever braise the beef, wave hello.', ['wave()']), ('Cannot braise the beef, wave hello.', ['wave()']), ("Shouldn't braise the beef, wave hello.", ['wave()']), ('Do not quickly braise the beef, wave hello.', ['wave()']), ('Grab the red block near the braise.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the braising liquid, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_braise():
    assert _plan('Stop braising the beef.') == ["stop()"]
