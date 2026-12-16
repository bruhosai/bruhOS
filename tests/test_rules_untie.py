"""A untie instruction must not plan the rest and report success.

No whitelist skill can untie, so planning the rest of the instruction
would seal a successful episode for untying that never happened. The
planner must return no plan instead, while negated ("do not untie",
"without untying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Untie the rope and wave hello.', 'Untying the rope, grab the red block.', 'Grab the red block, then untie the rope.', 'He unties the rope, wave hello.', 'Never wave, untie the rope and grab the red block.', 'Untie the rope, then stand up.'])
def test_untie_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not untie the rope, wave hello.', ['wave()']), ('Without untying the rope, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never untie the rope, wave hello.', ['wave()']), ('Do not ever untie the rope, wave hello.', ['wave()']), ('Cannot untie the rope, wave hello.', ['wave()']), ("Shouldn't untie the rope, wave hello.", ['wave()']), ('Do not quickly untie the rope, wave hello.', ['wave()']), ('Do not wave or untie the rope, grab the red block.', ['wave()']), ('Do not jump or untie the rope, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Without waving or untying the rope, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_untie():
    assert _plan('Stop untying the rope.') == ["stop()"]
