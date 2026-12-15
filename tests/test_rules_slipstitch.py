"""Slipstitch instruction must not plan the rest and report success.

No whitelist skill can slipstitch, so planning the rest of the instruction
would seal a successful episode for slipstitching that never happened. The
planner must return no plan instead, while negated ("do not slipstitch",
"without slipstitching", coordinated "do not grab or slipstitch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old slipstitch bin", "my red slipstitch bin", "the freshly slipstitched red block") --
and passive descriptions ("the red block that was slipstitched", "was just
slipstitched", "that got slipstitched", "that is getting slipstitched") plan exactly as
before, and stop still wins. "Do not only slipstitch ..." stays an
instruction; "do not ever again slipstitch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot slipstitches
the hem", "The robot must slipstitch the hem"), while the demonstrative form
"Grab that freshly slipstitched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Slipstitch the hem and wave hello.', 'Slipstitching the hem, grab the red block.', 'Grab the red block, then slipstitch the hem.', 'He slipstitches the hem, wave hello.', 'Never wave, slipstitch the hem and grab the red block.', 'Slipstitch the hem, then stand up.'])
def test_slipstitch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not slipstitch the hem, wave hello.', ['wave()']), ('Without slipstitching the hem, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never slipstitch the hem, wave hello.', ['wave()']), ('Do not ever slipstitch the hem, wave hello.', ['wave()']), ('Cannot slipstitch the hem, wave hello.', ['wave()']), ("Shouldn't slipstitch the hem, wave hello.", ['wave()']), ('Do not quickly slipstitch the hem, wave hello.', ['wave()']), ('Grab the red block near the slipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red slipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly slipstitched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old slipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red slipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was slipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly slipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got slipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets slipstitched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting slipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or slipstitch the hem, stand up.', ['stand_up()']), ('Do not grab the big red block or slipstitch the hem, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_slipstitch():
    assert _plan('Stop slipstitching the hem.') == ['stop()']


def test_slipstitch_review_controls():
    assert _plan('Do not only slipstitch the hem, wave hello.') == []
    assert _plan('Do not ever again slipstitch the hem, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now slipstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just slipstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot slipstitches the hem, wave hello.') == []
    assert _plan('The robot must slipstitch the hem, wave hello.') == []
    assert _plan('Grab that freshly slipstitched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or slipstitch the wall.', []), ('Do not merely slipstitch the wall, wave hello.', []), ('Do not simply slipstitch the wall, wave hello.', []), ('Do not solely slipstitch the wall, wave hello.', []), ('Do not grab or slipstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or slipstitch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor slipstitch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from slipstitching the wall, wave hello.', ['wave()']), ('Avoid slipstitching the wall, wave hello.', ['wave()']), ('Skip slipstitching the wall, wave hello.', ['wave()']), ('The robots slipstitch seams, wave hello.', []), ('The big robots slipstitch seams, wave hello.', []), ('The robots quickly slipstitch seams, wave hello.', []), ('Do not just slipstitch the seam, wave hello.', ['wave()']), ('Do not now slipstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass slipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children slipstitch hides, wave hello.', []), ('The robots do slipstitch hides, wave hello.', []), ('Do not grab the block, wave or slipstitch the wall, stand up.', [])])
def test_slipstitch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or slipstitch the wall.', []), ('Do not merely slipstitch the wall, wave hello.', []), ('Do not simply slipstitch the wall, wave hello.', []), ('Do not solely slipstitch the wall, wave hello.', []), ('Do not grab or slipstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or slipstitch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor slipstitch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from slipstitching the wall, wave hello.', ['wave()']), ('Avoid slipstitching the wall, wave hello.', ['wave()']), ('Skip slipstitching the wall, wave hello.', ['wave()']), ('The robots in the lab slipstitch seams, wave hello.', []), ('The robots that work slipstitch seams, wave hello.', []), ('The police slipstitch trays, wave hello.', []), ('The alumni slipstitch trays, wave hello.', []), ('Do not grab the big red block near the blue box or slipstitch the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly slipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently slipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Slipstitching is slow, wave hello.', ['wave()']), ('Slipstitch bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots slipstitch seams, wave hello.', []), ('The big robots slipstitch seams, wave hello.', []), ('The robots quickly slipstitch seams, wave hello.', []), ('Do not just slipstitch the seam, wave hello.', ['wave()']), ('Do not now slipstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass slipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children slipstitch hides, wave hello.', []), ('The robots do slipstitch hides, wave hello.', []), ('Do not grab the block, wave or slipstitch the wall, stand up.', []), ('The robots often slipstitch seams, wave hello.', []), ('The robots together slipstitch seams, wave hello.', [])])
def test_slipstitch_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
