"""Notarize instruction must not plan the rest and report success.

No whitelist skill can notarize, so planning the rest of the instruction
would seal a successful episode for notarizing that never happened. The
planner must return no plan instead, while negated ("do not notarize",
"without notarizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Notarize the document and wave hello.', 'Notarizing the document, grab the red block.', 'Grab the red block, then notarize the document.', 'He notarizes the document, wave hello.', 'Never wave, notarize the document and grab the red block.', 'Notarize the document, then stand up.', 'After you notarized the document, wave hello.'])
def test_notarize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not notarize the document, wave hello.', ['wave()']), ('Without notarizing the document, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never notarize the document, wave hello.', ['wave()']), ('Do not ever notarize the document, wave hello.', ['wave()']), ('Cannot notarize the document, wave hello.', ['wave()']), ("Shouldn't notarize the document, wave hello.", ['wave()']), ('Do not quickly notarize the document, wave hello.', ['wave()']), ('Grab the notarized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the notarize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_notarize():
    assert _plan("Stop notarizing the document.") == ["stop()"]
