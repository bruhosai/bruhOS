"""Stenter instruction must not plan the rest and report success.

No whitelist skill can stenter, so planning the rest of the instruction
would seal a successful episode for stentering that never happened. The
planner must return no plan instead, while negated ("do not stenter",
"without stentering", coordinated "do not grab or stenter"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old stenter bin", "my red stenter bin", "the freshly stentered red block") --
and passive descriptions ("the red block that was stentered", "was just
stentered", "that got stentered", "that is getting stentered") plan exactly as
before, and stop still wins. "Do not only stenter ..." stays an
instruction; "do not ever again stenter ..." does not. The noun
exemption never covers a subject verb phrase ("The robot stenters
the cloth", "The robot must stenter the cloth"), while the demonstrative form
"Grab that freshly stentered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stenter the cloth and wave hello.', 'Stentering the cloth, grab the red block.', 'Grab the red block, then stenter the cloth.', 'He stenters the cloth, wave hello.', 'Never wave, stenter the cloth and grab the red block.', 'Stenter the cloth, then stand up.'])
def test_stenter_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stenter the cloth, wave hello.', ['wave()']), ('Without stentering the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stenter the cloth, wave hello.', ['wave()']), ('Do not ever stenter the cloth, wave hello.', ['wave()']), ('Cannot stenter the cloth, wave hello.', ['wave()']), ("Shouldn't stenter the cloth, wave hello.", ['wave()']), ('Do not quickly stenter the cloth, wave hello.', ['wave()']), ('Grab the red block near the stenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red stenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly stentered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old stenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red stenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was stentered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly stentered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got stentered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets stentered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting stentered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or stenter the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or stenter the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stenter():
    assert _plan('Stop stentering the cloth.') == ['stop()']


def test_stenter_review_controls():
    assert _plan('Do not only stenter the cloth, wave hello.') == []
    assert _plan('Do not ever again stenter the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now stentered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just stentered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot stenters the cloth, wave hello.') == []
    assert _plan('The robot must stenter the cloth, wave hello.') == []
    assert _plan('Grab that freshly stentered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or stenter the wall.', []), ('Do not merely stenter the wall, wave hello.', []), ('Do not simply stenter the wall, wave hello.', []), ('Do not solely stenter the wall, wave hello.', []), ('Do not grab or stenter the wall, wave hello.', ['wave()']), ('Do not grab the big red block or stenter the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor stenter the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from stentering the wall, wave hello.', ['wave()']), ('Avoid stentering the wall, wave hello.', ['wave()']), ('Skip stentering the wall, wave hello.', ['wave()']), ('The robots stenter seams, wave hello.', []), ('The big robots stenter seams, wave hello.', []), ('The robots quickly stenter seams, wave hello.', []), ('Do not just stenter the seam, wave hello.', ['wave()']), ('Do not now stenter the seam, wave hello.', ['wave()']), ('Grab the red block near the glass stenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children stenter hides, wave hello.', []), ('The robots do stenter hides, wave hello.', []), ('Do not grab the block, wave or stenter the wall, stand up.', [])])
def test_stenter_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or stenter the wall.', []), ('Do not merely stenter the wall, wave hello.', []), ('Do not simply stenter the wall, wave hello.', []), ('Do not solely stenter the wall, wave hello.', []), ('Do not grab or stenter the wall, wave hello.', ['wave()']), ('Do not grab the big red block or stenter the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor stenter the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from stentering the wall, wave hello.', ['wave()']), ('Avoid stentering the wall, wave hello.', ['wave()']), ('Skip stentering the wall, wave hello.', ['wave()']), ('The robots in the lab stenter seams, wave hello.', []), ('The robots that work stenter seams, wave hello.', []), ('The police stenter trays, wave hello.', []), ('The alumni stenter trays, wave hello.', []), ('Do not grab the big red block near the blue box or stenter the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly stentered.', ['walk_toward(target=red_block)', 'grab()']), ('The robots stenter seams, wave hello.', []), ('The big robots stenter seams, wave hello.', []), ('The robots quickly stenter seams, wave hello.', []), ('Do not just stenter the seam, wave hello.', ['wave()']), ('Do not now stenter the seam, wave hello.', ['wave()']), ('Grab the red block near the glass stenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children stenter hides, wave hello.', []), ('The robots do stenter hides, wave hello.', []), ('Do not grab the block, wave or stenter the wall, stand up.', []), ('The robots often stenter seams, wave hello.', []), ('The robots together stenter seams, wave hello.', [])])
def test_stenter_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
