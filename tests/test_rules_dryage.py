"""Dryage instruction must not plan the rest and report success.

No whitelist skill can dryage, so planning the rest of the instruction
would seal a successful episode for dryaging that never happened. The
planner must return no plan instead, while negated ("do not dryage",
"without dryaging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dryage the beef and wave hello.', 'Dryageing the beef, grab the red block.', 'Grab the red block, then dryage the beef.', 'He dryages the beef, wave hello.', 'Never wave, dryage the beef and grab the red block.', 'Dryage the beef, then stand up.', 'After you dryaged the beef, wave hello.'])
def test_dryage_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dryage the beef, wave hello.', ['wave()']), ('Without dryaging the beef, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dryage the beef, wave hello.', ['wave()']), ('Do not ever dryage the beef, wave hello.', ['wave()']), ('Cannot dryage the beef, wave hello.', ['wave()']), ("Shouldn't dryage the beef, wave hello.", ['wave()']), ('Do not quickly dryage the beef, wave hello.', ['wave()']), ('Grab the dryaged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the dryaged beef.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dryage():
    assert _plan("Stop dryaging the beef.") == ["stop()"]
