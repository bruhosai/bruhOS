"""Patch instruction must not plan the rest and report success.

No whitelist skill can patch, so planning the rest of the instruction
would seal a successful episode for patching that never happened. The
planner must return no plan instead, while negated ("do not patch",
"without patching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Patch the jacket and wave hello.', 'Patching the jacket, grab the red block.', 'Grab the red block, then patch the jacket.', 'He patches the jacket, wave hello.', 'Never wave, patch the jacket and grab the red block.', 'Patch the jacket, then stand up.'])
def test_patch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not patch the jacket, wave hello.', ['wave()']), ('Without patching the jacket, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never patch the jacket, wave hello.', ['wave()']), ('Do not ever patch the jacket, wave hello.', ['wave()']), ('Cannot patch the jacket, wave hello.', ['wave()']), ("Shouldn't patch the jacket, wave hello.", ['wave()']), ('Do not quickly patch the jacket, wave hello.', ['wave()']), ('Grab the red block near the patch.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the eye patch, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_patch():
    assert _plan('Stop patching the jacket.') == ["stop()"]
