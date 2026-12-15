"""Tambour instruction must not plan the rest and report success.

No whitelist skill can tambour, so planning the rest of the instruction
would seal a successful episode for tambouring that never happened. The
planner must return no plan instead, while negated ("do not tambour",
"without tambouring", coordinated "do not grab or tambour"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old tambour bin", "my red tambour bin", "the freshly tamboured red block") --
and passive descriptions ("the red block that was tamboured", "was just
tamboured", "that got tamboured", "that is getting tamboured") plan exactly as
before, and stop still wins. "Do not only tambour ..." stays an
instruction; "do not ever again tambour ..." does not. The noun
exemption never covers a subject verb phrase ("The robot tambours
the cloth", "The robot must tambour the cloth"), while the demonstrative form
"Grab that freshly tamboured red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tambour the cloth and wave hello.', 'Tambouring the cloth, grab the red block.', 'Grab the red block, then tambour the cloth.', 'He tambours the cloth, wave hello.', 'Never wave, tambour the cloth and grab the red block.', 'Tambour the cloth, then stand up.'])
def test_tambour_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tambour the cloth, wave hello.', ['wave()']), ('Without tambouring the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tambour the cloth, wave hello.', ['wave()']), ('Do not ever tambour the cloth, wave hello.', ['wave()']), ('Cannot tambour the cloth, wave hello.', ['wave()']), ("Shouldn't tambour the cloth, wave hello.", ['wave()']), ('Do not quickly tambour the cloth, wave hello.', ['wave()']), ('Grab the red block near the tambour bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red tambour bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tamboured red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old tambour bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red tambour bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tamboured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tamboured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got tamboured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets tamboured every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting tamboured.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or tambour the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or tambour the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tambour():
    assert _plan('Stop tambouring the cloth.') == ['stop()']


def test_tambour_review_controls():
    assert _plan('Do not only tambour the cloth, wave hello.') == []
    assert _plan('Do not ever again tambour the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now tamboured.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just tamboured.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot tambours the cloth, wave hello.') == []
    assert _plan('The robot must tambour the cloth, wave hello.') == []
    assert _plan('Grab that freshly tamboured red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or tambour the wall.', []), ('Do not merely tambour the wall, wave hello.', []), ('Do not simply tambour the wall, wave hello.', []), ('Do not solely tambour the wall, wave hello.', []), ('Do not grab or tambour the wall, wave hello.', ['wave()']), ('Do not grab the big red block or tambour the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor tambour the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from tambouring the wall, wave hello.', ['wave()']), ('Avoid tambouring the wall, wave hello.', ['wave()']), ('Skip tambouring the wall, wave hello.', ['wave()']), ('The robots in the lab tambour seams, wave hello.', []), ('The robots that work tambour seams, wave hello.', []), ('The police tambour trays, wave hello.', []), ('The alumni tambour trays, wave hello.', []), ('Do not grab the big red block near the blue box or tambour the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly tamboured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently tamboured.', ['walk_toward(target=red_block)', 'grab()']), ('Tambouring is slow, wave hello.', ['wave()']), ('Tambour bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the tambours.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining tamboured, wave hello.', []), ('Do a tambour wave.', []), ('Do not grab and tambour the wall, wave hello.', ['wave()']), ('Do not under any circumstances tambour the wall, wave hello.', ['wave()']), ('Ta mbour the wall and wave hello.', []), ('Do not ta mbour the wall, wave hello.', ['wave()']), ('The robots tambour seams, wave hello.', []), ('The big robots tambour seams, wave hello.', []), ('The robots quickly tambour seams, wave hello.', []), ('Do not just tambour the seam, wave hello.', ['wave()']), ('Do not now tambour the seam, wave hello.', ['wave()']), ('Grab the red block near the glass tambour bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children tambour hides, wave hello.', []), ('The robots do tambour hides, wave hello.', []), ('Do not grab the block, wave or tambour the wall, stand up.', []), ('The robots often tambour seams, wave hello.', []), ('The robots together tambour seams, wave hello.', [])])
def test_tambour_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
