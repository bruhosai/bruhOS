"""Overseed instruction must not plan the rest and report success.

No whitelist skill can overseed, so planning the rest of the instruction
would seal a successful episode for overseeding that never happened. The
planner must return no plan instead, while negated ("do not overseed",
"without overseeding", coordinated "do not grab or overseed"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
overseed bin", "my red overseed bin", "the freshly overseeded red block") --
and passive descriptions ("the red block that was overseeded", "was freshly
overseeded", "that got overseeded", "that is getting overseeded") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Overseed the lawn and wave hello.', 'Overseeding the lawn, grab the red block.', 'Grab the red block, then overseed the lawn.', 'He overseeds the lawn, wave hello.', 'Never wave, overseed the lawn and grab the red block.', 'Overseed the lawn, then stand up.'])
def test_overseed_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not overseed the lawn, wave hello.', ['wave()']), ('Without overseeding the lawn, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never overseed the lawn, wave hello.', ['wave()']), ('Do not ever overseed the lawn, wave hello.', ['wave()']), ('Cannot overseed the lawn, wave hello.', ['wave()']), ("Shouldn't overseed the lawn, wave hello.", ['wave()']), ('Do not quickly overseed the lawn, wave hello.', ['wave()']), ('Grab the red block near the overseed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red overseed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly overseeded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new overseed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red overseed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was overseeded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly overseeded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got overseeded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets overseeded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting overseeded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or overseed the lawn, stand up.', ['stand_up()']), ('Do not grab the big red block or overseed the lawn, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_overseed():
    assert _plan('Stop overseeding the lawn.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot overseeds the lawn, wave hello.', []), ('The robot must overseed the lawn, wave hello.', []), ('My robot overseeds the lawn, wave hello.', []), ('Grab that freshly overseed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again overseed the lawn, wave hello.', ['wave()']), ('Do not only overseed the lawn, wave hello.', []), ('Grab the red block near the big shiny new red overseed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just overseed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now overseed.', ['walk_toward(target=red_block)', 'grab()'])])
def test_overseed_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
