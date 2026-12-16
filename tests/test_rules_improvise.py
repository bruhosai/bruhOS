"""Improvise instruction must not plan the rest and report success.

No whitelist skill can improvise, so planning the rest of the instruction
would seal a successful episode for improvising that never happened. The
planner must return no plan instead, while negated ("do not improvise",
"without improvising", coordinated "do not grab or improvise"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
improvise bin", "my red improvise bin", "the freshly improvised red block") --
and passive descriptions ("the red block that was improvised", "was freshly
improvised") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Improvise the melody and wave hello.', 'Improvising the melody, grab the red block.', 'Grab the red block, then improvise the melody.', 'He improvises the melody, wave hello.', 'Never wave, improvise the melody and grab the red block.', 'Improvise the melody, then stand up.'])
def test_improvise_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not improvise the melody, wave hello.', ['wave()']), ('Without improvising the melody, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never improvise the melody, wave hello.', ['wave()']), ('Do not ever improvise the melody, wave hello.', ['wave()']), ('Cannot improvise the melody, wave hello.', ['wave()']), ("Shouldn't improvise the melody, wave hello.", ['wave()']), ('Do not quickly improvise the melody, wave hello.', ['wave()']), ('Grab the red block near the improvise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red improvise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly improvised red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new improvise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red improvise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was improvised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly improvised.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or improvise the melody, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_improvise():
    assert _plan('Stop improvising the melody.') == ['stop()']
