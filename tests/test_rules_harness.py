"""Harness instruction must not plan the rest and report success.

No whitelist skill can harness, so planning the rest of the instruction
would seal a successful episode for harnessing that never happened. The
planner must return no plan instead, while negated ("do not harness",
"without harnessing", coordinated "do not grab or harness"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
harness bin", "my red harness bin", "the freshly harnessed red block") --
and passive descriptions ("the red block that was harnessed", "was freshly
harnessed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Harness the horse and wave hello.', 'Harnessing the horse, grab the red block.', 'Grab the red block, then harness the horse.', 'He harnesses the horse, wave hello.', 'Never wave, harness the horse and grab the red block.', 'Harness the horse, then stand up.'])
def test_harness_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not harness the horse, wave hello.', ['wave()']), ('Without harnessing the horse, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never harness the horse, wave hello.', ['wave()']), ('Do not ever harness the horse, wave hello.', ['wave()']), ('Cannot harness the horse, wave hello.', ['wave()']), ("Shouldn't harness the horse, wave hello.", ['wave()']), ('Do not quickly harness the horse, wave hello.', ['wave()']), ('Grab the red block near the harness bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red harness bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly harnessed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new harness bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red harness bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was harnessed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly harnessed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or harness the horse, stand up.', ['stand_up()']), ('Grab the red block that gets harnessed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or harness the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_harness():
    assert _plan('Stop harnessing the horse.') == ['stop()']
