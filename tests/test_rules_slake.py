"""Slake instruction must not plan the rest and report success.

No whitelist skill can slake, so planning the rest of the instruction
would seal a successful episode for slaking that never happened. The
planner must return no plan instead, while negated ("do not slake",
"without slaking", coordinated "do not grab or slake"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old slake bin", "my red slake bin", "the freshly slaked red block") --
and passive descriptions ("the red block that was slaked", "was just
slaked", "that got slaked", "that is getting slaked") plan exactly as
before, and stop still wins. "Do not only slake ..." stays an
instruction; "do not ever again slake ..." does not. The noun
exemption never covers a subject verb phrase ("The robot slakes
the lime", "The robot must slake the lime"), while the demonstrative form
"Grab that freshly slaked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Slake the lime and wave hello.', 'Slaking the lime, grab the red block.', 'Grab the red block, then slake the lime.', 'He slakes the lime, wave hello.', 'Never wave, slake the lime and grab the red block.', 'Slake the lime, then stand up.'])
def test_slake_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not slake the lime, wave hello.', ['wave()']), ('Without slaking the lime, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never slake the lime, wave hello.', ['wave()']), ('Do not ever slake the lime, wave hello.', ['wave()']), ('Cannot slake the lime, wave hello.', ['wave()']), ("Shouldn't slake the lime, wave hello.", ['wave()']), ('Do not quickly slake the lime, wave hello.', ['wave()']), ('Grab the red block near the slake bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red slake bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly slaked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old slake bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red slake bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was slaked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly slaked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got slaked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets slaked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting slaked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or slake the lime, stand up.', ['stand_up()']), ('Do not grab the big red block or slake the lime, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_slake():
    assert _plan('Stop slaking the lime.') == ['stop()']


def test_slake_review_controls():
    assert _plan('Do not only slake the lime, wave hello.') == []
    assert _plan('Do not ever again slake the lime, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now slaked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just slaked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot slakes the lime, wave hello.') == []
    assert _plan('The robot must slake the lime, wave hello.') == []
    assert _plan('Grab that freshly slaked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or slake the wall.', []), ('Do not merely slake the wall, wave hello.', []), ('Do not simply slake the wall, wave hello.', []), ('Do not solely slake the wall, wave hello.', []), ('Do not grab or slake the wall, wave hello.', ['wave()']), ('Do not grab the big red block or slake the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor slake the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from slaking the wall, wave hello.', ['wave()']), ('Avoid slaking the wall, wave hello.', ['wave()']), ('Skip slaking the wall, wave hello.', ['wave()']), ('The robots in the lab slake seams, wave hello.', []), ('The robots that work slake seams, wave hello.', []), ('The police slake trays, wave hello.', []), ('The alumni slake trays, wave hello.', []), ('Do not grab the big red block near the blue box or slake the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly slaked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently slaked.', ['walk_toward(target=red_block)', 'grab()']), ('Slaking is slow, wave hello.', ['wave()']), ('Slake bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the slakes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining slaked, wave hello.', []), ('Do a slake wave.', []), ('Do not grab and slake the wall, wave hello.', ['wave()']), ('Do not under any circumstances slake the wall, wave hello.', ['wave()']), ('Sl ake the wall and wave hello.', []), ('Do not sl ake the wall, wave hello.', ['wave()']), ('Grab the red block and use the slake on it.', []), ('Grab the red block and apply the slake to it.', []), ('Wave hello and pour the slake on the block.', []), ('Grab the red block near the slake on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots slake seams, wave hello.', []), ('The big robots slake seams, wave hello.', []), ('The robots quickly slake seams, wave hello.', []), ('Do not just slake the seam, wave hello.', ['wave()']), ('Do not now slake the seam, wave hello.', ['wave()']), ('Grab the red block near the glass slake bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children slake hides, wave hello.', []), ('The robots do slake hides, wave hello.', []), ('Do not grab the block, wave or slake the wall, stand up.', []), ('The robots often slake seams, wave hello.', []), ('The robots together slake seams, wave hello.', [])])
def test_slake_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
