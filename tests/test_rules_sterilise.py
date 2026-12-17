"""Sterilise instruction must not plan the rest and report success.

No whitelist skill can sterilise, so planning the rest of the instruction
would seal a successful episode for sterilising that never happened. The
planner must return no plan instead, while negated ("do not sterilise",
"without sterilising") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sterilise the instrument and wave hello.', 'Sterilising the instrument, grab the red block.', 'Grab the red block, then sterilise the instrument.', 'He sterilises the instrument, wave hello.', 'Never wave, sterilise the instrument and grab the red block.', 'Sterilise the instrument, then stand up.', 'After you sterilised the instrument, wave hello.'])
def test_sterilise_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sterilise the instrument, wave hello.', ['wave()']), ('Without sterilising the instrument, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sterilise the instrument, wave hello.', ['wave()']), ('Do not ever sterilise the instrument, wave hello.', ['wave()']), ('Cannot sterilise the instrument, wave hello.', ['wave()']), ("Shouldn't sterilise the instrument, wave hello.", ['wave()']), ('Do not quickly sterilise the instrument, wave hello.', ['wave()']), ('Grab the sterilised red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the sterilise.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sterilise():
    assert _plan("Stop sterilising the instrument.") == ["stop()"]
