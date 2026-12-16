"""Electroplate instruction must not plan the rest and report success.

No whitelist skill can electroplate, so planning the rest of the instruction
would seal a successful episode for electroplating that never happened. The
planner must return no plan instead, while negated ("do not electroplate",
"without electroplating", coordinated "do not grab or electroplate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
electroplate bin", "my red electroplate bin", "the freshly electroplated red block") --
and passive descriptions ("the red block that was electroplated", "was freshly
electroplated", "that got electroplated", "that is getting electroplated") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Electroplate the spoon and wave hello.', 'Electroplating the spoon, grab the red block.', 'Grab the red block, then electroplate the spoon.', 'He electroplates the spoon, wave hello.', 'Never wave, electroplate the spoon and grab the red block.', 'Electroplate the spoon, then stand up.'])
def test_electroplate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not electroplate the spoon, wave hello.', ['wave()']), ('Without electroplating the spoon, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never electroplate the spoon, wave hello.', ['wave()']), ('Do not ever electroplate the spoon, wave hello.', ['wave()']), ('Cannot electroplate the spoon, wave hello.', ['wave()']), ("Shouldn't electroplate the spoon, wave hello.", ['wave()']), ('Do not quickly electroplate the spoon, wave hello.', ['wave()']), ('Grab the red block near the electroplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red electroplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly electroplated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new electroplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red electroplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was electroplated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly electroplated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got electroplated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets electroplated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting electroplated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or electroplate the spoon, stand up.', ['stand_up()']), ('Do not grab the big red block or electroplate the spoon, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_electroplate():
    assert _plan('Stop electroplating the spoon.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot electroplates the spoon, wave hello.', []), ('The robot must electroplate the spoon, wave hello.', []), ('My robot electroplates the spoon, wave hello.', []), ('Grab that freshly electroplated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again electroplate the spoon, wave hello.', ['wave()']), ('Do not only electroplate the spoon, wave hello.', []), ('Grab the red block near the big shiny new red electroplate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just electroplated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now electroplated.', ['walk_toward(target=red_block)', 'grab()'])])
def test_electroplate_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
