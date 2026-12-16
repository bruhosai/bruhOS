"""A tie instruction must not plan the rest and report success.

No whitelist skill can tie, so planning the rest of the instruction
would seal a successful episode for tying that never happened. The
planner must return no plan instead, while negated ("do not tie",
"without tying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tie the rope and wave hello.', 'Tying the rope, grab the red block.', 'Grab the red block, then tie the rope.', 'He ties the rope, wave hello.', 'Never wave, tie the rope and grab the red block.', 'Tie the rope, then stand up.'])
def test_tie_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tie the rope, wave hello.', ['wave()']), ('Without tying the rope, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tie the rope, wave hello.', ['wave()']), ('Do not ever tie the rope, wave hello.', ['wave()']), ('Cannot tie the rope, wave hello.', ['wave()']), ("Shouldn't tie the rope, wave hello.", ['wave()']), ('Do not quickly tie the rope, wave hello.', ['wave()']), ('Grab the red block next to a tie.', ['walk_toward(target=red_block)', 'grab()']), ('Grab my tie-dye shirt and wave hello.', ['wave()']), ('Do not jump or tie the rope, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tie():
    assert _plan('Stop tying the rope.') == ["stop()"]
