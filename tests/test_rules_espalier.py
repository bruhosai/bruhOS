"""Espalier instruction must not plan the rest and report success.

No whitelist skill can espalier, so planning the rest of the instruction
would seal a successful episode for espaliering that never happened. The
planner must return no plan instead, while negated ("do not espalier",
"without espaliering", coordinated "do not grab or espalier"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
espalier bin", "my red espalier bin", "the freshly espaliered red block") --
and passive descriptions ("the red block that was espaliered", "was freshly
espaliered", "that got espaliered", "that is getting espaliered") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Espalier the pear tree and wave hello.', 'Espaliering the pear tree, grab the red block.', 'Grab the red block, then espalier the pear tree.', 'He espaliers the pear tree, wave hello.', 'Never wave, espalier the pear tree and grab the red block.', 'Espalier the pear tree, then stand up.'])
def test_espalier_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not espalier the pear tree, wave hello.', ['wave()']), ('Without espaliering the pear tree, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never espalier the pear tree, wave hello.', ['wave()']), ('Do not ever espalier the pear tree, wave hello.', ['wave()']), ('Cannot espalier the pear tree, wave hello.', ['wave()']), ("Shouldn't espalier the pear tree, wave hello.", ['wave()']), ('Do not quickly espalier the pear tree, wave hello.', ['wave()']), ('Grab the red block near the espalier bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red espalier bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly espaliered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new espalier bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red espalier bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was espaliered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly espaliered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got espaliered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets espaliered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting espaliered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or espalier the pear tree, stand up.', ['stand_up()']), ('Do not grab the big red block or espalier the pear tree, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_espalier():
    assert _plan('Stop espaliering the pear tree.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot espaliers the pear tree, wave hello.', []), ('The robot must espalier the pear tree, wave hello.', []), ('My robot espaliers the pear tree, wave hello.', []), ('Grab that freshly espaliered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again espalier the pear tree, wave hello.', ['wave()']), ('Do not only espalier the pear tree, wave hello.', []), ('Grab the red block near the big shiny new red espalier bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just espaliered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now espaliered.', ['walk_toward(target=red_block)', 'grab()'])])
def test_espalier_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
