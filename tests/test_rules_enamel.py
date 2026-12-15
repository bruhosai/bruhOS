"""Enamel instruction must not plan the rest and report success.

No whitelist skill can enamel, so planning the rest of the instruction
would seal a successful episode for enameling that never happened. The
planner must return no plan instead, while negated ("do not enamel",
"without enameling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Enamel the panel and wave hello.', 'Enameling the panel, grab the red block.', 'Grab the red block, then enamel the panel.', 'He enamels the panel, wave hello.', 'Never wave, enamel the panel and grab the red block.', 'Enamel the panel, then stand up.', 'After you enameled the panel, wave hello.'])
def test_enamel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not enamel the panel, wave hello.', ['wave()']), ('Without enameling the panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never enamel the panel, wave hello.', ['wave()']), ('Do not ever enamel the panel, wave hello.', ['wave()']), ('Cannot enamel the panel, wave hello.', ['wave()']), ("Shouldn't enamel the panel, wave hello.", ['wave()']), ('Do not quickly enamel the panel, wave hello.', ['wave()']), ('Grab the enameled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the enamel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_enamel():
    assert _plan("Stop enameling the panel.") == ["stop()"]
