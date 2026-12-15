"""Collagraph instruction must not plan the rest and report success.

No whitelist skill can collagraph, so planning the rest of the instruction
would seal a successful episode for collagraphing that never happened. The
planner must return no plan instead, while negated ("do not collagraph",
"without collagraphing", coordinated "do not grab or collagraph"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old collagraph bin", "my red collagraph bin", "the freshly collagraphed red block") --
and passive descriptions ("the red block that was collagraphed", "was just
collagraphed", "that got collagraphed", "that is getting collagraphed") plan exactly as
before, and stop still wins. "Do not only collagraph ..." stays an
instruction; "do not ever again collagraph ..." does not. The noun
exemption never covers a subject verb phrase ("The robot collagraphs
the plate", "The robot must collagraph the plate"), while the demonstrative form
"Grab that freshly collagraphed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Collagraph the plate and wave hello.', 'Collagraphing the plate, grab the red block.', 'Grab the red block, then collagraph the plate.', 'He collagraphs the plate, wave hello.', 'Never wave, collagraph the plate and grab the red block.', 'Collagraph the plate, then stand up.'])
def test_collagraph_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not collagraph the plate, wave hello.', ['wave()']), ('Without collagraphing the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never collagraph the plate, wave hello.', ['wave()']), ('Do not ever collagraph the plate, wave hello.', ['wave()']), ('Cannot collagraph the plate, wave hello.', ['wave()']), ("Shouldn't collagraph the plate, wave hello.", ['wave()']), ('Do not quickly collagraph the plate, wave hello.', ['wave()']), ('Grab the red block near the collagraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red collagraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly collagraphed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old collagraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red collagraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was collagraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly collagraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got collagraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets collagraphed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting collagraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or collagraph the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or collagraph the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_collagraph():
    assert _plan('Stop collagraphing the plate.') == ['stop()']


def test_collagraph_review_controls():
    assert _plan('Do not only collagraph the plate, wave hello.') == []
    assert _plan('Do not ever again collagraph the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now collagraphed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just collagraphed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot collagraphs the plate, wave hello.') == []
    assert _plan('The robot must collagraph the plate, wave hello.') == []
    assert _plan('Grab that freshly collagraphed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or collagraph the wall.', []), ('Do not merely collagraph the wall, wave hello.', []), ('Do not simply collagraph the wall, wave hello.', []), ('Do not solely collagraph the wall, wave hello.', []), ('Grab the red block, neither wave nor collagraph the wall.', ['wave()']), ('Refrain from collagraphing the wall, wave hello.', ['wave()']), ('Avoid collagraphing the wall, wave hello.', ['wave()']), ('Skip collagraphing the wall, wave hello.', ['wave()']), ('The robots in the lab collagraph seams, wave hello.', []), ('The robots that work collagraph seams, wave hello.', []), ('The police collagraph trays, wave hello.', []), ('The alumni collagraph trays, wave hello.', []), ('Do not grab the big red block near the blue box or collagraph the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly collagraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently collagraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Collagraphing is slow, wave hello.', ['wave()']), ('Collagraph bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots collagraph seams, wave hello.', []), ('The big robots collagraph seams, wave hello.', []), ('The robots quickly collagraph seams, wave hello.', []), ('Do not just collagraph the seam, wave hello.', ['wave()']), ('Do not now collagraph the seam, wave hello.', ['wave()']), ('Grab the red block near the glass collagraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children collagraph hides, wave hello.', []), ('The robots do collagraph hides, wave hello.', []), ('Do not grab the block, wave or collagraph the wall, stand up.', []), ('The robots often collagraph seams, wave hello.', []), ('The robots together collagraph seams, wave hello.', [])])
def test_collagraph_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
