"""Kilnform instruction must not plan the rest and report success.

No whitelist skill can kilnform, so planning the rest of the instruction
would seal a successful episode for kilnforming that never happened. The
planner must return no plan instead, while negated ("do not kilnform",
"without kilnforming", coordinated "do not grab or kilnform"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old kilnform bin", "my red kilnform bin", "the freshly kilnformed red block") --
and passive descriptions ("the red block that was kilnformed", "was just
kilnformed", "that got kilnformed", "that is getting kilnformed") plan exactly as
before, and stop still wins. "Do not only kilnform ..." stays an
instruction; "do not ever again kilnform ..." does not. The noun
exemption never covers a subject verb phrase ("The robot kilnforms
the glass", "The robot must kilnform the glass"), while the demonstrative form
"Grab that freshly kilnformed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Kilnform the glass and wave hello.', 'Kilnforming the glass, grab the red block.', 'Grab the red block, then kilnform the glass.', 'He kilnforms the glass, wave hello.', 'Never wave, kilnform the glass and grab the red block.', 'Kilnform the glass, then stand up.'])
def test_kilnform_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not kilnform the glass, wave hello.', ['wave()']), ('Without kilnforming the glass, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never kilnform the glass, wave hello.', ['wave()']), ('Do not ever kilnform the glass, wave hello.', ['wave()']), ('Cannot kilnform the glass, wave hello.', ['wave()']), ("Shouldn't kilnform the glass, wave hello.", ['wave()']), ('Do not quickly kilnform the glass, wave hello.', ['wave()']), ('Grab the red block near the kilnform bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red kilnform bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly kilnformed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old kilnform bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red kilnform bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was kilnformed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly kilnformed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got kilnformed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets kilnformed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting kilnformed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or kilnform the glass, stand up.', ['stand_up()']), ('Do not grab the big red block or kilnform the glass, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_kilnform():
    assert _plan('Stop kilnforming the glass.') == ['stop()']


def test_kilnform_review_controls():
    assert _plan('Do not only kilnform the glass, wave hello.') == []
    assert _plan('Do not ever again kilnform the glass, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now kilnformed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just kilnformed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot kilnforms the glass, wave hello.') == []
    assert _plan('The robot must kilnform the glass, wave hello.') == []
    assert _plan('Grab that freshly kilnformed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or kilnform the wall.', []), ('Do not merely kilnform the wall, wave hello.', []), ('Do not simply kilnform the wall, wave hello.', []), ('Do not solely kilnform the wall, wave hello.', []), ('Grab the red block, neither wave nor kilnform the wall.', ['wave()']), ('Refrain from kilnforming the wall, wave hello.', ['wave()']), ('Avoid kilnforming the wall, wave hello.', ['wave()']), ('Skip kilnforming the wall, wave hello.', ['wave()']), ('The robots in the lab kilnform seams, wave hello.', []), ('The robots that work kilnform seams, wave hello.', []), ('The police kilnform trays, wave hello.', []), ('The alumni kilnform trays, wave hello.', []), ('Do not grab the big red block near the blue box or kilnform the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly kilnformed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently kilnformed.', ['walk_toward(target=red_block)', 'grab()']), ('Kilnforming is slow, wave hello.', ['wave()']), ('Kilnform bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots kilnform seams, wave hello.', []), ('The big robots kilnform seams, wave hello.', []), ('The robots quickly kilnform seams, wave hello.', []), ('Do not just kilnform the seam, wave hello.', ['wave()']), ('Do not now kilnform the seam, wave hello.', ['wave()']), ('Grab the red block near the glass kilnform bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children kilnform hides, wave hello.', []), ('The robots do kilnform hides, wave hello.', []), ('Do not grab the block, wave or kilnform the wall, stand up.', []), ('The robots often kilnform seams, wave hello.', []), ('The robots together kilnform seams, wave hello.', []), ('Grab the red block near the kilnforms.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining kilnformed, wave hello.', []), ('Do a kilnform wave.', []), ('Do not grab and kilnform the wall, wave hello.', ['wave()']), ('Do not under any circumstances kilnform the wall, wave hello.', ['wave()']), ('Ki lnform the wall and wave hello.', []), ('Do not ki lnform the wall, wave hello.', ['wave()']), ('Grab the red block and use the kilnform on it.', []), ('Grab the red block and apply the kilnform to it.', []), ('Wave hello and pour the kilnform on the block.', []), ('Grab the red block near the kilnform on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Kilnform is slow, wave hello.', ['wave()']), ('Kilnform coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab kilnform seams, wave hello.', []), ('The robots that work in the big lab kilnform seams, wave hello.', []), ('Grab the red block kilnformed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block kilnformed, wave hello.', []), ('Grab the red block that remains kilnformed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems kilnformed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or kilnform the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or kilnform the wall, stand up.', ['stand_up()']), ('No more kilnforming, wave hello.', ['wave()']), ('Instead of kilnforming, wave hello.', ['wave()']), ('Rather than kilnform the wall, wave hello.', ['wave()']), ('Instead of waving, kilnform the wall.', []), ('Kilnform-free boards are red, wave hello.', ['wave()']), ('Kilnforming the board is slow, wave hello.', ['wave()']), ('Kilnforming seams takes time, wave hello.', ['wave()']), ('Kilnforming the board, grab the red block.', []), ('Kil-nform the wall and wave hello.', [])])
def test_kilnform_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
