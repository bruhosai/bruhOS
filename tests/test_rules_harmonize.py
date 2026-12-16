"""Harmonize instruction must not plan the rest and report success.

No whitelist skill can harmonize, so planning the rest of the instruction
would seal a successful episode for harmonizing that never happened. The
planner must return no plan instead, while negated ("do not harmonize",
"without harmonizing", coordinated "do not grab or harmonize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
harmonize bin", "my red harmonize bin", "the freshly harmonized red block") --
and passive descriptions ("the red block that was harmonized", "was freshly
harmonized") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Harmonize the melody and wave hello.', 'Harmonizing the melody, grab the red block.', 'Grab the red block, then harmonize the melody.', 'He harmonizes the melody, wave hello.', 'Never wave, harmonize the melody and grab the red block.', 'Harmonize the melody, then stand up.'])
def test_harmonize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not harmonize the melody, wave hello.', ['wave()']), ('Without harmonizing the melody, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never harmonize the melody, wave hello.', ['wave()']), ('Do not ever harmonize the melody, wave hello.', ['wave()']), ('Cannot harmonize the melody, wave hello.', ['wave()']), ("Shouldn't harmonize the melody, wave hello.", ['wave()']), ('Do not quickly harmonize the melody, wave hello.', ['wave()']), ('Grab the red block near the harmonize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red harmonize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly harmonized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new harmonize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red harmonize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was harmonized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly harmonized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or harmonize the melody, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_harmonize():
    assert _plan('Stop harmonizing the melody.') == ['stop()']
