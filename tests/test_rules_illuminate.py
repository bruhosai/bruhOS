"""Illuminate instruction must not plan the rest and report success.

No whitelist skill can illuminate, so planning the rest of the instruction
would seal a successful episode for illuminating that never happened. The
planner must return no plan instead, while negated ("do not illuminate",
"without illuminating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Illuminate the stage and wave hello.', 'Illuminating the stage, grab the red block.', 'Grab the red block, then illuminate the stage.', 'He illuminates the stage, wave hello.', 'Never wave, illuminate the stage and grab the red block.', 'Illuminate the stage, then stand up.'])
def test_illuminate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not illuminate the stage, wave hello.', ['wave()']), ('Without illuminating the stage, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never illuminate the stage, wave hello.', ['wave()']), ('Do not ever illuminate the stage, wave hello.', ['wave()']), ('Cannot illuminate the stage, wave hello.', ['wave()']), ("Shouldn't illuminate the stage, wave hello.", ['wave()']), ('Do not quickly illuminate the stage, wave hello.', ['wave()']), ('Grab the red block near the illuminate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly illuminated red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_illuminate():
    assert _plan('Stop illuminating the stage.') == ["stop()"]
