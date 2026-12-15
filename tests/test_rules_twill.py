"""Twill instruction must not plan the rest and report success.

No whitelist skill can twill, so planning the rest of the instruction
would seal a successful episode for twilling that never happened. The
planner must return no plan instead, while negated ("do not twill",
"without twilling", coordinated "do not grab or twill"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old twill bin", "my red twill bin", "the freshly twilled red block") --
and passive descriptions ("the red block that was twilled", "was just
twilled", "that got twilled", "that is getting twilled") plan exactly as
before, and stop still wins. "Do not only twill ..." stays an
instruction; "do not ever again twill ..." does not. The noun
exemption never covers a subject verb phrase ("The robot twills
the cloth", "The robot must twill the cloth"), while the demonstrative form
"Grab that freshly twilled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Twill the cloth and wave hello.', 'Twilling the cloth, grab the red block.', 'Grab the red block, then twill the cloth.', 'He twills the cloth, wave hello.', 'Never wave, twill the cloth and grab the red block.', 'Twill the cloth, then stand up.'])
def test_twill_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not twill the cloth, wave hello.', ['wave()']), ('Without twilling the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never twill the cloth, wave hello.', ['wave()']), ('Do not ever twill the cloth, wave hello.', ['wave()']), ('Cannot twill the cloth, wave hello.', ['wave()']), ("Shouldn't twill the cloth, wave hello.", ['wave()']), ('Do not quickly twill the cloth, wave hello.', ['wave()']), ('Grab the red block near the twill bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red twill bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly twilled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old twill bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red twill bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was twilled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly twilled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got twilled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets twilled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting twilled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or twill the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or twill the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_twill():
    assert _plan('Stop twilling the cloth.') == ['stop()']


def test_twill_review_controls():
    assert _plan('Do not only twill the cloth, wave hello.') == []
    assert _plan('Do not ever again twill the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now twilled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just twilled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot twills the cloth, wave hello.') == []
    assert _plan('The robot must twill the cloth, wave hello.') == []
    assert _plan('Grab that freshly twilled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or twill the wall.', []), ('Do not merely twill the wall, wave hello.', []), ('Do not simply twill the wall, wave hello.', []), ('Do not solely twill the wall, wave hello.', []), ('Do not grab or twill the wall, wave hello.', ['wave()']), ('Do not grab the big red block or twill the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor twill the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from twilling the wall, wave hello.', ['wave()']), ('Avoid twilling the wall, wave hello.', ['wave()']), ('Skip twilling the wall, wave hello.', ['wave()']), ('The robots in the lab twill seams, wave hello.', []), ('The robots that work twill seams, wave hello.', []), ('The police twill trays, wave hello.', []), ('The alumni twill trays, wave hello.', []), ('Do not grab the big red block near the blue box or twill the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly twilled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently twilled.', ['walk_toward(target=red_block)', 'grab()']), ('Twilling is slow, wave hello.', ['wave()']), ('Twill bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the twills.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining twilled, wave hello.', []), ('Do a twill wave.', []), ('Do not grab and twill the wall, wave hello.', ['wave()']), ('Do not under any circumstances twill the wall, wave hello.', ['wave()']), ('Tw ill the wall and wave hello.', []), ('Do not tw ill the wall, wave hello.', ['wave()']), ('Grab the red block and use the twill on it.', []), ('Grab the red block and apply the twill to it.', []), ('Wave hello and pour the twill on the block.', []), ('Grab the red block near the twill on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots twill seams, wave hello.', []), ('The big robots twill seams, wave hello.', []), ('The robots quickly twill seams, wave hello.', []), ('Do not just twill the seam, wave hello.', ['wave()']), ('Do not now twill the seam, wave hello.', ['wave()']), ('Grab the red block near the glass twill bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children twill hides, wave hello.', []), ('The robots do twill hides, wave hello.', []), ('Do not grab the block, wave or twill the wall, stand up.', []), ('The robots often twill seams, wave hello.', []), ('The robots together twill seams, wave hello.', [])])
def test_twill_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
