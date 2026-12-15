"""Splint instruction must not plan the rest and report success.

No whitelist skill can splint, so planning the rest of the instruction
would seal a successful episode for splinting that never happened. The
planner must return no plan instead, while negated ("do not splint",
"without splinting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Splint the leg and wave hello.', 'Splinting the leg, grab the red block.', 'Grab the red block, then splint the leg.', 'He splints the leg, wave hello.', 'Never wave, splint the leg and grab the red block.', 'Splint the leg, then stand up.', 'After you splinted the leg, wave hello.'])
def test_splint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not splint the leg, wave hello.', ['wave()']), ('Without splinting the leg, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never splint the leg, wave hello.', ['wave()']), ('Do not ever splint the leg, wave hello.', ['wave()']), ('Cannot splint the leg, wave hello.', ['wave()']), ("Shouldn't splint the leg, wave hello.", ['wave()']), ('Do not quickly splint the leg, wave hello.', ['wave()']), ('Grab the splinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the splinted cloth.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_splint():
    assert _plan("Stop splinting the leg.") == ["stop()"]
