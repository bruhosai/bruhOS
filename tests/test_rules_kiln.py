"""Kiln instruction must not plan the rest and report success.

No whitelist skill can kiln, so planning the rest of the instruction
would seal a successful episode for kilning that never happened. The
planner must return no plan instead, while negated ("do not kiln",
"without kilning", coordinated "do not grab or kiln"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old kiln bin", "my red kiln bin", "the freshly kilned red block") --
and passive descriptions ("the red block that was kilned", "was just
kilned", "that got kilned", "that is getting kilned") plan exactly as
before, and stop still wins. "Do not only kiln ..." stays an
instruction; "do not ever again kiln ..." does not. The noun
exemption never covers a subject verb phrase ("The robot kilns
the vase", "The robot must kiln the vase"), while the demonstrative form
"Grab that freshly kilned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Kiln the vase and wave hello.', 'Kilning the vase, grab the red block.', 'Grab the red block, then kiln the vase.', 'He kilns the vase, wave hello.', 'Never wave, kiln the vase and grab the red block.', 'Kiln the vase, then stand up.'])
def test_kiln_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not kiln the vase, wave hello.', ['wave()']), ('Without kilning the vase, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never kiln the vase, wave hello.', ['wave()']), ('Do not ever kiln the vase, wave hello.', ['wave()']), ('Cannot kiln the vase, wave hello.', ['wave()']), ("Shouldn't kiln the vase, wave hello.", ['wave()']), ('Do not quickly kiln the vase, wave hello.', ['wave()']), ('Grab the red block near the kiln bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red kiln bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly kilned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old kiln bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red kiln bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was kilned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly kilned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got kilned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets kilned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting kilned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or kiln the vase, stand up.', ['stand_up()']), ('Do not grab the big red block or kiln the vase, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_kiln():
    assert _plan('Stop kilning the vase.') == ['stop()']


def test_kiln_review_controls():
    assert _plan('Do not only kiln the vase, wave hello.') == []
    assert _plan('Do not ever again kiln the vase, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now kilned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just kilned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot kilns the vase, wave hello.') == []
    assert _plan('The robot must kiln the vase, wave hello.') == []
    assert _plan('Grab that freshly kilned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or kiln the wall.', []), ('Do not merely kiln the wall, wave hello.', []), ('Do not simply kiln the wall, wave hello.', []), ('Do not solely kiln the wall, wave hello.', []), ('Do not grab or kiln the wall, wave hello.', ['wave()']), ('Do not grab the big red block or kiln the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor kiln the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from kilning the wall, wave hello.', ['wave()']), ('Avoid kilning the wall, wave hello.', ['wave()']), ('Skip kilning the wall, wave hello.', ['wave()']), ('The robots in the lab kiln seams, wave hello.', []), ('The robots that work kiln seams, wave hello.', []), ('The police kiln trays, wave hello.', []), ('The alumni kiln trays, wave hello.', []), ('Do not grab the big red block near the blue box or kiln the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly kilned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently kilned.', ['walk_toward(target=red_block)', 'grab()']), ('Kilning is slow, wave hello.', ['wave()']), ('Kiln bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots kiln seams, wave hello.', []), ('The big robots kiln seams, wave hello.', []), ('The robots quickly kiln seams, wave hello.', []), ('Do not just kiln the seam, wave hello.', ['wave()']), ('Do not now kiln the seam, wave hello.', ['wave()']), ('Grab the red block near the glass kiln bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children kiln hides, wave hello.', []), ('The robots do kiln hides, wave hello.', []), ('Do not grab the block, wave or kiln the wall, stand up.', []), ('The robots often kiln seams, wave hello.', []), ('The robots together kiln seams, wave hello.', [])])
def test_kiln_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
