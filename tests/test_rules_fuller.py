"""Fuller instruction must not plan the rest and report success.

No whitelist skill can fuller, so planning the rest of the instruction
would seal a successful episode for fullering that never happened. The
planner must return no plan instead, while negated ("do not fuller",
"without fullering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fuller the cloth and wave hello.', 'Fullering the cloth, grab the red block.', 'Grab the red block, then fuller the cloth.', 'He fullers the cloth, wave hello.', 'Never wave, fuller the cloth and grab the red block.', 'Fuller the cloth, then stand up.', 'After you fullered the cloth, wave hello.'])
def test_fuller_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fuller the cloth, wave hello.', ['wave()']), ('Without fullering the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fuller the cloth, wave hello.', ['wave()']), ('Do not ever fuller the cloth, wave hello.', ['wave()']), ('Cannot fuller the cloth, wave hello.', ['wave()']), ("Shouldn't fuller the cloth, wave hello.", ['wave()']), ('Do not quickly fuller the cloth, wave hello.', ['wave()']), ('Grab the fullered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the fullered cloth.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fuller():
    assert _plan("Stop fullering the cloth.") == ["stop()"]
