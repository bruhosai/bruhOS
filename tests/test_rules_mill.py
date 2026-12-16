"""Mill instruction must not plan the rest and report success.

No whitelist skill can mill, so planning the rest of the instruction
would seal a successful episode for milling that never happened. The
planner must return no plan instead, while negated ("do not mill",
"without milling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mill the billet and wave hello.', 'Milling the billet, grab the red block.', 'Grab the red block, then mill the billet.', 'He mills the billet, wave hello.', 'Never wave, mill the billet and grab the red block.', 'Mill the billet, then stand up.', 'After you milled the billet, wave hello.'])
def test_mill_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mill the billet, wave hello.', ['wave()']), ('Without milling the billet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mill the billet, wave hello.', ['wave()']), ('Do not ever mill the billet, wave hello.', ['wave()']), ('Cannot mill the billet, wave hello.', ['wave()']), ("Shouldn't mill the billet, wave hello.", ['wave()']), ('Do not quickly mill the billet, wave hello.', ['wave()']), ('Grab the milled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the mill.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mill():
    assert _plan("Stop milling the billet.") == ["stop()"]
