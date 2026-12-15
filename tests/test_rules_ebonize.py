"""Ebonize instruction must not plan the rest and report success.

No whitelist skill can ebonize, so planning the rest of the instruction
would seal a successful episode for ebonizing that never happened. The
planner must return no plan instead, while negated ("do not ebonize",
"without ebonizing", coordinated "do not grab or ebonize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old ebonize bin", "my red ebonize bin", "the freshly ebonized red block") --
and passive descriptions ("the red block that was ebonized", "was just
ebonized", "that got ebonized", "that is getting ebonized") plan exactly as
before, and stop still wins. "Do not only ebonize ..." stays an
instruction; "do not ever again ebonize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot ebonizes
the wood", "The robot must ebonize the wood"), while the demonstrative form
"Grab that freshly ebonized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ebonize the wood and wave hello.', 'Ebonizing the wood, grab the red block.', 'Grab the red block, then ebonize the wood.', 'He ebonizes the wood, wave hello.', 'Never wave, ebonize the wood and grab the red block.', 'Ebonize the wood, then stand up.'])
def test_ebonize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ebonize the wood, wave hello.', ['wave()']), ('Without ebonizing the wood, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ebonize the wood, wave hello.', ['wave()']), ('Do not ever ebonize the wood, wave hello.', ['wave()']), ('Cannot ebonize the wood, wave hello.', ['wave()']), ("Shouldn't ebonize the wood, wave hello.", ['wave()']), ('Do not quickly ebonize the wood, wave hello.', ['wave()']), ('Grab the red block near the ebonize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ebonize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly ebonized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old ebonize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red ebonize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was ebonized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly ebonized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got ebonized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets ebonized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting ebonized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or ebonize the wood, stand up.', ['stand_up()']), ('Do not grab the big red block or ebonize the wood, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ebonize():
    assert _plan('Stop ebonizing the wood.') == ['stop()']


def test_ebonize_review_controls():
    assert _plan('Do not only ebonize the wood, wave hello.') == []
    assert _plan('Do not ever again ebonize the wood, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now ebonized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just ebonized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot ebonizes the wood, wave hello.') == []
    assert _plan('The robot must ebonize the wood, wave hello.') == []
    assert _plan('Grab that freshly ebonized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ebonize the wall.', []), ('Do not merely ebonize the wall, wave hello.', []), ('Do not simply ebonize the wall, wave hello.', []), ('Do not solely ebonize the wall, wave hello.', []), ('Do not grab or ebonize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or ebonize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor ebonize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from ebonizing the wall, wave hello.', ['wave()']), ('Avoid ebonizing the wall, wave hello.', ['wave()']), ('Skip ebonizing the wall, wave hello.', ['wave()']), ('The robots in the lab ebonize seams, wave hello.', []), ('The robots that work ebonize seams, wave hello.', []), ('The police ebonize trays, wave hello.', []), ('The alumni ebonize trays, wave hello.', []), ('Do not grab the big red block near the blue box or ebonize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly ebonized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently ebonized.', ['walk_toward(target=red_block)', 'grab()']), ('Ebonizing is slow, wave hello.', ['wave()']), ('Ebonize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots ebonize seams, wave hello.', []), ('The big robots ebonize seams, wave hello.', []), ('The robots quickly ebonize seams, wave hello.', []), ('Do not just ebonize the seam, wave hello.', ['wave()']), ('Do not now ebonize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ebonize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children ebonize hides, wave hello.', []), ('The robots do ebonize hides, wave hello.', []), ('Do not grab the block, wave or ebonize the wall, stand up.', []), ('The robots often ebonize seams, wave hello.', []), ('The robots together ebonize seams, wave hello.', [])])
def test_ebonize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
