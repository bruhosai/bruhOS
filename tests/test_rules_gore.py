"""Gore instruction must not plan the rest and report success.

No whitelist skill can gore, so planning the rest of the instruction
would seal a successful episode for goring that never happened. The
planner must return no plan instead, while negated ("do not gore",
"without goring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Gore the fabric panel and wave hello.', 'Goring the fabric panel, grab the red block.', 'Grab the red block, then gore the fabric panel.', 'He gores the fabric panel, wave hello.', 'Never wave, gore the fabric panel and grab the red block.', 'Gore the fabric panel, then stand up.', 'After you gored the fabric panel, wave hello.'])
def test_gore_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not gore the fabric panel, wave hello.', ['wave()']), ('Without goring the fabric panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never gore the fabric panel, wave hello.', ['wave()']), ('Do not ever gore the fabric panel, wave hello.', ['wave()']), ('Cannot gore the fabric panel, wave hello.', ['wave()']), ("Shouldn't gore the fabric panel, wave hello.", ['wave()']), ('Do not quickly gore the fabric panel, wave hello.', ['wave()']), ('Grab the gored red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the gored panel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_gore():
    assert _plan("Stop goring the fabric panel.") == ["stop()"]
