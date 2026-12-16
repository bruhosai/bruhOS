"""Emboss instruction must not plan the rest and report success.

No whitelist skill can emboss, so planning the rest of the instruction
would seal a successful episode for embossing that never happened. The
planner must return no plan instead, while negated ("do not emboss",
"without embossing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Emboss the leather and wave hello.', 'Embossing the leather, grab the red block.', 'Grab the red block, then emboss the leather.', 'He embosses the leather, wave hello.', 'Never wave, emboss the leather and grab the red block.', 'Emboss the leather, then stand up.', 'After you embossed the leather, wave hello.'])
def test_emboss_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not emboss the leather, wave hello.', ['wave()']), ('Without embossing the leather, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never emboss the leather, wave hello.', ['wave()']), ('Do not ever emboss the leather, wave hello.', ['wave()']), ('Cannot emboss the leather, wave hello.', ['wave()']), ("Shouldn't emboss the leather, wave hello.", ['wave()']), ('Do not quickly emboss the leather, wave hello.', ['wave()']), ('Grab the embossed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the emboss.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_emboss():
    assert _plan("Stop embossing the leather.") == ["stop()"]
