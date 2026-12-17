"""Trephine instruction must not plan the rest and report success.

No whitelist skill can trephine, so planning the rest of the instruction
would seal a successful episode for trephining that never happened. The
planner must return no plan instead, while negated ("do not trephine",
"without trephining") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Trephine the skull and wave hello.', 'Trephining the skull, grab the red block.', 'Grab the red block, then trephine the skull.', 'He trephines the skull, wave hello.', 'Never wave, trephine the skull and grab the red block.', 'Trephine the skull, then stand up.', 'After you trephined the skull, wave hello.'])
def test_trephine_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not trephine the skull, wave hello.', ['wave()']), ('Without trephining the skull, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never trephine the skull, wave hello.', ['wave()']), ('Do not ever trephine the skull, wave hello.', ['wave()']), ('Cannot trephine the skull, wave hello.', ['wave()']), ("Shouldn't trephine the skull, wave hello.", ['wave()']), ('Do not quickly trephine the skull, wave hello.', ['wave()']), ('Grab the trephined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the trephine.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_trephine():
    assert _plan("Stop trephining the skull.") == ["stop()"]
