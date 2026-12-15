"""Kier instruction must not plan the rest and report success.

No whitelist skill can kier, so planning the rest of the instruction
would seal a successful episode for kiering that never happened. The
planner must return no plan instead, while negated ("do not kier",
"without kiering", coordinated "do not grab or kier"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old kier bin", "my red kier bin", "the freshly kiered red block") --
and passive descriptions ("the red block that was kiered", "was just
kiered", "that got kiered", "that is getting kiered") plan exactly as
before, and stop still wins. "Do not only kier ..." stays an
instruction; "do not ever again kier ..." does not. The noun
exemption never covers a subject verb phrase ("The robot kiers
the cloth", "The robot must kier the cloth"), while the demonstrative form
"Grab that freshly kiered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Kier the cloth and wave hello.', 'Kiering the cloth, grab the red block.', 'Grab the red block, then kier the cloth.', 'He kiers the cloth, wave hello.', 'Never wave, kier the cloth and grab the red block.', 'Kier the cloth, then stand up.'])
def test_kier_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not kier the cloth, wave hello.', ['wave()']), ('Without kiering the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never kier the cloth, wave hello.', ['wave()']), ('Do not ever kier the cloth, wave hello.', ['wave()']), ('Cannot kier the cloth, wave hello.', ['wave()']), ("Shouldn't kier the cloth, wave hello.", ['wave()']), ('Do not quickly kier the cloth, wave hello.', ['wave()']), ('Grab the red block near the kier bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red kier bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly kiered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old kier bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red kier bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was kiered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly kiered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got kiered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets kiered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting kiered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or kier the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or kier the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_kier():
    assert _plan('Stop kiering the cloth.') == ['stop()']


def test_kier_review_controls():
    assert _plan('Do not only kier the cloth, wave hello.') == []
    assert _plan('Do not ever again kier the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now kiered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just kiered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot kiers the cloth, wave hello.') == []
    assert _plan('The robot must kier the cloth, wave hello.') == []
    assert _plan('Grab that freshly kiered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or kier the wall.', []), ('Do not merely kier the wall, wave hello.', []), ('Do not simply kier the wall, wave hello.', []), ('Do not solely kier the wall, wave hello.', []), ('Do not grab or kier the wall, wave hello.', ['wave()']), ('Do not grab the big red block or kier the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor kier the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from kiering the wall, wave hello.', ['wave()']), ('Avoid kiering the wall, wave hello.', ['wave()']), ('Skip kiering the wall, wave hello.', ['wave()']), ('The robots in the lab kier seams, wave hello.', []), ('The robots that work kier seams, wave hello.', []), ('The police kier trays, wave hello.', []), ('The alumni kier trays, wave hello.', []), ('Do not grab the big red block near the blue box or kier the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly kiered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently kiered.', ['walk_toward(target=red_block)', 'grab()']), ('Kiering is slow, wave hello.', ['wave()']), ('Kier bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots kier seams, wave hello.', []), ('The big robots kier seams, wave hello.', []), ('The robots quickly kier seams, wave hello.', []), ('Do not just kier the seam, wave hello.', ['wave()']), ('Do not now kier the seam, wave hello.', ['wave()']), ('Grab the red block near the glass kier bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children kier hides, wave hello.', []), ('The robots do kier hides, wave hello.', []), ('Do not grab the block, wave or kier the wall, stand up.', []), ('The robots often kier seams, wave hello.', []), ('The robots together kier seams, wave hello.', [])])
def test_kier_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
