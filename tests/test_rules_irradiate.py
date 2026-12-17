"""Irradiate instruction must not plan the rest and report success.

No whitelist skill can irradiate, so planning the rest of the instruction
would seal a successful episode for irradiating that never happened. The
planner must return no plan instead, while negated ("do not irradiate",
"without irradiating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Irradiate the sample and wave hello.', 'Irradiating the sample, grab the red block.', 'Grab the red block, then irradiate the sample.', 'He irradiates the sample, wave hello.', 'Never wave, irradiate the sample and grab the red block.', 'Irradiate the sample, then stand up.', 'After you irradiated the sample, wave hello.'])
def test_irradiate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not irradiate the sample, wave hello.', ['wave()']), ('Without irradiating the sample, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never irradiate the sample, wave hello.', ['wave()']), ('Do not ever irradiate the sample, wave hello.', ['wave()']), ('Cannot irradiate the sample, wave hello.', ['wave()']), ("Shouldn't irradiate the sample, wave hello.", ['wave()']), ('Do not quickly irradiate the sample, wave hello.', ['wave()']), ('Grab the irradiated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the irradiate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_irradiate():
    assert _plan("Stop irradiating the sample.") == ["stop()"]
