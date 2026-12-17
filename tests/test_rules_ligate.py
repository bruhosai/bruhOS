"""Ligate instruction must not plan the rest and report success.

No whitelist skill can ligate, so planning the rest of the instruction
would seal a successful episode for ligating that never happened. The
planner must return no plan instead, while negated ("do not ligate",
"without ligating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ligate the artery and wave hello.', 'Ligating the artery, grab the red block.', 'Grab the red block, then ligate the artery.', 'He ligates the artery, wave hello.', 'Never wave, ligate the artery and grab the red block.', 'Ligate the artery, then stand up.', 'After you ligated the artery, wave hello.'])
def test_ligate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ligate the artery, wave hello.', ['wave()']), ('Without ligating the artery, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ligate the artery, wave hello.', ['wave()']), ('Do not ever ligate the artery, wave hello.', ['wave()']), ('Cannot ligate the artery, wave hello.', ['wave()']), ("Shouldn't ligate the artery, wave hello.", ['wave()']), ('Do not quickly ligate the artery, wave hello.', ['wave()']), ('Grab the ligated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the ligate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ligate():
    assert _plan("Stop ligating the artery.") == ["stop()"]
