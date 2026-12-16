"""Cast instruction must not plan the rest and report success.

No whitelist skill can cast, so planning the rest of the instruction
would seal a successful episode for casting that never happened. The
planner must return no plan instead, while negated ("do not cast",
"without casting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cast the metal and wave hello.', 'Casting the metal, grab the red block.', 'Grab the red block, then cast the metal.', 'He casts the metal, wave hello.', 'Never wave, cast the metal and grab the red block.', 'Cast the metal, then stand up.'])
def test_cast_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cast the metal, wave hello.', ['wave()']), ('Without casting the metal, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cast the metal, wave hello.', ['wave()']), ('Do not ever cast the metal, wave hello.', ['wave()']), ('Cannot cast the metal, wave hello.', ['wave()']), ("Shouldn't cast the metal, wave hello.", ['wave()']), ('Do not quickly cast the metal, wave hello.', ['wave()']), ('Grab the red block near the cast.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the plaster cast red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cast():
    assert _plan('Stop casting the metal.') == ["stop()"]
