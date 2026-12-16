"""Fillet instruction must not plan the rest and report success.

No whitelist skill can fillet, so planning the rest of the instruction
would seal a successful episode for filleting that never happened. The
planner must return no plan instead, while negated ("do not fillet",
"without filleting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fillet the salmon and wave hello.', 'Filleting the salmon, grab the red block.', 'Grab the red block, then fillet the salmon.', 'He fillets the salmon, wave hello.', 'Never wave, fillet the salmon and grab the red block.', 'Fillet the salmon, then stand up.'])
def test_fillet_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fillet the salmon, wave hello.', ['wave()']), ('Without filleting the salmon, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fillet the salmon, wave hello.', ['wave()']), ('Do not ever fillet the salmon, wave hello.', ['wave()']), ('Cannot fillet the salmon, wave hello.', ['wave()']), ("Shouldn't fillet the salmon, wave hello.", ['wave()']), ('Do not quickly fillet the salmon, wave hello.', ['wave()']), ('Grab the red block near the fillet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red fillet bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fillet():
    assert _plan('Stop filleting the salmon.') == ["stop()"]
