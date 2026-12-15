"""Airlayer instruction must not plan the rest and report success.

No whitelist skill can airlayer, so planning the rest of the instruction
would seal a successful episode for airlayering that never happened. The
planner must return no plan instead, while negated ("do not airlayer",
"without airlayering", coordinated "do not grab or airlayer"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old airlayer bin", "my red airlayer bin", "the freshly airlayered red block") --
and passive descriptions ("the red block that was airlayered", "was just
airlayered", "that got airlayered", "that is getting airlayered") plan exactly as
before, and stop still wins. "Do not only airlayer ..." stays an
instruction; "do not ever again airlayer ..." does not. The noun
exemption never covers a subject verb phrase ("The robot airlayers
the branch", "The robot must airlayer the branch"), while the demonstrative form
"Grab that freshly airlayered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Airlayer the branch and wave hello.', 'Airlayering the branch, grab the red block.', 'Grab the red block, then airlayer the branch.', 'He airlayers the branch, wave hello.', 'Never wave, airlayer the branch and grab the red block.', 'Airlayer the branch, then stand up.'])
def test_airlayer_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not airlayer the branch, wave hello.', ['wave()']), ('Without airlayering the branch, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never airlayer the branch, wave hello.', ['wave()']), ('Do not ever airlayer the branch, wave hello.', ['wave()']), ('Cannot airlayer the branch, wave hello.', ['wave()']), ("Shouldn't airlayer the branch, wave hello.", ['wave()']), ('Do not quickly airlayer the branch, wave hello.', ['wave()']), ('Grab the red block near the airlayer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red airlayer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly airlayered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old airlayer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red airlayer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was airlayered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly airlayered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got airlayered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets airlayered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting airlayered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or airlayer the branch, stand up.', ['stand_up()']), ('Do not grab the big red block or airlayer the branch, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_airlayer():
    assert _plan('Stop airlayering the branch.') == ['stop()']


def test_airlayer_review_controls():
    assert _plan('Do not only airlayer the branch, wave hello.') == []
    assert _plan('Do not ever again airlayer the branch, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now airlayered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just airlayered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot airlayers the branch, wave hello.') == []
    assert _plan('The robot must airlayer the branch, wave hello.') == []
    assert _plan('Grab that freshly airlayered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or airlayer the wall.', []), ('Do not merely airlayer the wall, wave hello.', []), ('Do not simply airlayer the wall, wave hello.', []), ('Do not solely airlayer the wall, wave hello.', []), ('Grab the red block, neither wave nor airlayer the wall.', ['wave()']), ('Refrain from airlayering the wall, wave hello.', ['wave()']), ('Avoid airlayering the wall, wave hello.', ['wave()']), ('Skip airlayering the wall, wave hello.', ['wave()']), ('The robots in the lab airlayer seams, wave hello.', []), ('The robots that work airlayer seams, wave hello.', []), ('The police airlayer trays, wave hello.', []), ('The alumni airlayer trays, wave hello.', []), ('Do not grab the big red block near the blue box or airlayer the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly airlayered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently airlayered.', ['walk_toward(target=red_block)', 'grab()']), ('Airlayering is slow, wave hello.', ['wave()']), ('Airlayer bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots airlayer seams, wave hello.', []), ('The big robots airlayer seams, wave hello.', []), ('The robots quickly airlayer seams, wave hello.', []), ('Do not just airlayer the seam, wave hello.', ['wave()']), ('Do not now airlayer the seam, wave hello.', ['wave()']), ('Grab the red block near the glass airlayer bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children airlayer hides, wave hello.', []), ('The robots do airlayer hides, wave hello.', []), ('Do not grab the block, wave or airlayer the wall, stand up.', []), ('The robots often airlayer seams, wave hello.', []), ('The robots together airlayer seams, wave hello.', []), ('Grab the red block near the airlayers.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining airlayered, wave hello.', []), ('Do a airlayer wave.', []), ('Do not grab and airlayer the wall, wave hello.', ['wave()']), ('Do not under any circumstances airlayer the wall, wave hello.', ['wave()']), ('Ai rlayer the wall and wave hello.', []), ('Do not ai rlayer the wall, wave hello.', ['wave()']), ('Grab the red block and use the airlayer on it.', []), ('Grab the red block and apply the airlayer to it.', []), ('Wave hello and pour the airlayer on the block.', []), ('Grab the red block near the airlayer on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Airlayer is slow, wave hello.', ['wave()']), ('Airlayer coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab airlayer seams, wave hello.', []), ('The robots that work in the big lab airlayer seams, wave hello.', []), ('Grab the red block airlayered yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block airlayered, wave hello.', []), ('Grab the red block that remains airlayered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems airlayered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or airlayer the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or airlayer the wall, stand up.', ['stand_up()']), ('No more airlayering, wave hello.', ['wave()']), ('Instead of airlayering, wave hello.', ['wave()']), ('Rather than airlayer the wall, wave hello.', ['wave()']), ('Instead of waving, airlayer the wall.', []), ('Airlayer-free boards are red, wave hello.', ['wave()']), ('Airlayering the board is slow, wave hello.', ['wave()']), ('Airlayering seams takes time, wave hello.', ['wave()']), ('Airlayering the board, grab the red block.', []), ('Air-layer the wall and wave hello.', [])])
def test_airlayer_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
