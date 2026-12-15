"""Gig instruction must not plan the rest and report success.

No whitelist skill can gig, so planning the rest of the instruction
would seal a successful episode for gigging that never happened. The
planner must return no plan instead, while negated ("do not gig",
"without gigging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Gig the cloth and wave hello.', 'Gigging the cloth, grab the red block.', 'Grab the red block, then gig the cloth.', 'He gigs the cloth, wave hello.', 'Never wave, gig the cloth and grab the red block.', 'Gig the cloth, then stand up.', 'After you gigged the cloth, wave hello.'])
def test_gig_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not gig the cloth, wave hello.', ['wave()']), ('Without gigging the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never gig the cloth, wave hello.', ['wave()']), ('Do not ever gig the cloth, wave hello.', ['wave()']), ('Cannot gig the cloth, wave hello.', ['wave()']), ("Shouldn't gig the cloth, wave hello.", ['wave()']), ('Do not quickly gig the cloth, wave hello.', ['wave()']), ('Grab the gigged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the gigged cloth.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_gig():
    assert _plan("Stop gigging the cloth.") == ["stop()"]
