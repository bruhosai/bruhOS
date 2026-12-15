"""Rennet instruction must not plan the rest and report success.

No whitelist skill can rennet, so planning the rest of the instruction
would seal a successful episode for renneting that never happened. The
planner must return no plan instead, while negated ("do not rennet",
"without renneting", coordinated "do not grab or rennet"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old rennet bin", "my red rennet bin", "the freshly renneted red block") --
and passive descriptions ("the red block that was renneted", "was just
renneted", "that got renneted", "that is getting renneted") plan exactly as
before, and stop still wins. "Do not only rennet ..." stays an
instruction; "do not ever again rennet ..." does not. The noun
exemption never covers a subject verb phrase ("The robot rennets
the milk", "The robot must rennet the milk"), while the demonstrative form
"Grab that freshly renneted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rennet the milk and wave hello.', 'Renneting the milk, grab the red block.', 'Grab the red block, then rennet the milk.', 'He rennets the milk, wave hello.', 'Never wave, rennet the milk and grab the red block.', 'Rennet the milk, then stand up.'])
def test_rennet_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rennet the milk, wave hello.', ['wave()']), ('Without renneting the milk, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rennet the milk, wave hello.', ['wave()']), ('Do not ever rennet the milk, wave hello.', ['wave()']), ('Cannot rennet the milk, wave hello.', ['wave()']), ("Shouldn't rennet the milk, wave hello.", ['wave()']), ('Do not quickly rennet the milk, wave hello.', ['wave()']), ('Grab the red block near the rennet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rennet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly renneted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old rennet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red rennet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was renneted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly renneted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got renneted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets renneted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting renneted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or rennet the milk, stand up.', ['stand_up()']), ('Do not grab the big red block or rennet the milk, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rennet():
    assert _plan('Stop renneting the milk.') == ['stop()']


def test_rennet_review_controls():
    assert _plan('Do not only rennet the milk, wave hello.') == []
    assert _plan('Do not ever again rennet the milk, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now renneted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just renneted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot rennets the milk, wave hello.') == []
    assert _plan('The robot must rennet the milk, wave hello.') == []
    assert _plan('Grab that freshly renneted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or rennet the wall.', []), ('Do not merely rennet the wall, wave hello.', []), ('Do not simply rennet the wall, wave hello.', []), ('Do not solely rennet the wall, wave hello.', []), ('Do not grab or rennet the wall, wave hello.', ['wave()']), ('Do not grab the big red block or rennet the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor rennet the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from renneting the wall, wave hello.', ['wave()']), ('Avoid renneting the wall, wave hello.', ['wave()']), ('Skip renneting the wall, wave hello.', ['wave()']), ('The robots in the lab rennet seams, wave hello.', []), ('The robots that work rennet seams, wave hello.', []), ('The police rennet trays, wave hello.', []), ('The alumni rennet trays, wave hello.', []), ('Do not grab the big red block near the blue box or rennet the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly renneted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently renneted.', ['walk_toward(target=red_block)', 'grab()']), ('Renneting is slow, wave hello.', ['wave()']), ('Rennet bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the rennets.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining renneted, wave hello.', []), ('Do a rennet wave.', []), ('Do not grab and rennet the wall, wave hello.', ['wave()']), ('Do not under any circumstances rennet the wall, wave hello.', ['wave()']), ('Re nnet the wall and wave hello.', []), ('Do not re nnet the wall, wave hello.', ['wave()']), ('The robots rennet seams, wave hello.', []), ('The big robots rennet seams, wave hello.', []), ('The robots quickly rennet seams, wave hello.', []), ('Do not just rennet the seam, wave hello.', ['wave()']), ('Do not now rennet the seam, wave hello.', ['wave()']), ('Grab the red block near the glass rennet bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children rennet hides, wave hello.', []), ('The robots do rennet hides, wave hello.', []), ('Do not grab the block, wave or rennet the wall, stand up.', []), ('The robots often rennet seams, wave hello.', []), ('The robots together rennet seams, wave hello.', [])])
def test_rennet_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
