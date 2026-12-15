"""Disbud instruction must not plan the rest and report success.

No whitelist skill can disbud, so planning the rest of the instruction
would seal a successful episode for disbudding that never happened. The
planner must return no plan instead, while negated ("do not disbud",
"without disbudding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Disbud the rose and wave hello.', 'Disbudding the rose, grab the red block.', 'Grab the red block, then disbud the rose.', 'He disbuds the rose, wave hello.', 'Never wave, disbud the rose and grab the red block.', 'Disbud the rose, then stand up.', 'After you disbudded the rose, wave hello.'])
def test_disbud_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not disbud the rose, wave hello.', ['wave()']), ('Without disbudding the rose, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never disbud the rose, wave hello.', ['wave()']), ('Do not ever disbud the rose, wave hello.', ['wave()']), ('Cannot disbud the rose, wave hello.', ['wave()']), ("Shouldn't disbud the rose, wave hello.", ['wave()']), ('Do not quickly disbud the rose, wave hello.', ['wave()']), ('Grab the disbudded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the disbudded rose.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_disbud():
    assert _plan("Stop disbudding the rose.") == ["stop()"]
