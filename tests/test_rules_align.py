"""Align instruction must not plan the rest and report success.

No whitelist skill can align, so planning the rest of the instruction
would seal a successful episode for aligning that never happened. The
planner must return no plan instead, while negated ("do not align",
"without aligning", coordinated "do not grab or align"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
align bin", "my red align bin", "the freshly aligned red block") --
and passive descriptions ("the red block that was aligned", "was freshly
aligned") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Align the wheels and wave hello.', 'Aligning the wheels, grab the red block.', 'Grab the red block, then align the wheels.', 'He aligns the wheels, wave hello.', 'Never wave, align the wheels and grab the red block.', 'Align the wheels, then stand up.'])
def test_align_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not align the wheels, wave hello.', ['wave()']), ('Without aligning the wheels, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never align the wheels, wave hello.', ['wave()']), ('Do not ever align the wheels, wave hello.', ['wave()']), ('Cannot align the wheels, wave hello.', ['wave()']), ("Shouldn't align the wheels, wave hello.", ['wave()']), ('Do not quickly align the wheels, wave hello.', ['wave()']), ('Grab the red block near the align bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red align bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly aligned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new align bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red align bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was aligned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly aligned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or align the wheels, stand up.', ['stand_up()']), ('Grab the red block that gets aligned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or align the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_align():
    assert _plan('Stop aligning the wheels.') == ['stop()']
