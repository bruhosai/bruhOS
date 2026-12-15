"""Rout instruction must not plan the rest and report success.

No whitelist skill can rout, so planning the rest of the instruction
would seal a successful episode for routing that never happened. The
planner must return no plan instead, while negated ("do not rout",
"without routing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rout the panel and wave hello.', 'Routing the panel, grab the red block.', 'Grab the red block, then rout the panel.', 'He routs the panel, wave hello.', 'Never wave, rout the panel and grab the red block.', 'Rout the panel, then stand up.', 'After you routed the panel, wave hello.'])
def test_rout_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rout the panel, wave hello.', ['wave()']), ('Without routing the panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rout the panel, wave hello.', ['wave()']), ('Do not ever rout the panel, wave hello.', ['wave()']), ('Cannot rout the panel, wave hello.', ['wave()']), ("Shouldn't rout the panel, wave hello.", ['wave()']), ('Do not quickly rout the panel, wave hello.', ['wave()']), ('Grab the routed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the rout.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rout():
    assert _plan("Stop routing the panel.") == ["stop()"]
