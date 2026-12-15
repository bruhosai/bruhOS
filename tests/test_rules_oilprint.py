"""Oilprint instruction must not plan the rest and report success.

No whitelist skill can oilprint, so planning the rest of the instruction
would seal a successful episode for oilprinting that never happened. The
planner must return no plan instead, while negated ("do not oilprint",
"without oilprinting", coordinated "do not grab or oilprint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old oilprint bin", "my red oilprint bin", "the freshly oilprinted red block") --
and passive descriptions ("the red block that was oilprinted", "was just
oilprinted", "that got oilprinted", "that is getting oilprinted") plan exactly as
before, and stop still wins. "Do not only oilprint ..." stays an
instruction; "do not ever again oilprint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot oilprints
the print", "The robot must oilprint the print"), while the demonstrative form
"Grab that freshly oilprinted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Oilprint the print and wave hello.', 'Oilprinting the print, grab the red block.', 'Grab the red block, then oilprint the print.', 'He oilprints the print, wave hello.', 'Never wave, oilprint the print and grab the red block.', 'Oilprint the print, then stand up.'])
def test_oilprint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not oilprint the print, wave hello.', ['wave()']), ('Without oilprinting the print, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never oilprint the print, wave hello.', ['wave()']), ('Do not ever oilprint the print, wave hello.', ['wave()']), ('Cannot oilprint the print, wave hello.', ['wave()']), ("Shouldn't oilprint the print, wave hello.", ['wave()']), ('Do not quickly oilprint the print, wave hello.', ['wave()']), ('Grab the red block near the oilprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red oilprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly oilprinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old oilprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red oilprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was oilprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly oilprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got oilprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets oilprinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting oilprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or oilprint the print, stand up.', ['stand_up()']), ('Do not grab the big red block or oilprint the print, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_oilprint():
    assert _plan('Stop oilprinting the print.') == ['stop()']


def test_oilprint_review_controls():
    assert _plan('Do not only oilprint the print, wave hello.') == []
    assert _plan('Do not ever again oilprint the print, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now oilprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just oilprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot oilprints the print, wave hello.') == []
    assert _plan('The robot must oilprint the print, wave hello.') == []
    assert _plan('Grab that freshly oilprinted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or oilprint the wall.', []), ('Do not merely oilprint the wall, wave hello.', []), ('Do not simply oilprint the wall, wave hello.', []), ('Do not solely oilprint the wall, wave hello.', []), ('Grab the red block, neither wave nor oilprint the wall.', ['wave()']), ('Refrain from oilprinting the wall, wave hello.', ['wave()']), ('Avoid oilprinting the wall, wave hello.', ['wave()']), ('Skip oilprinting the wall, wave hello.', ['wave()']), ('The robots in the lab oilprint seams, wave hello.', []), ('The robots that work oilprint seams, wave hello.', []), ('The police oilprint trays, wave hello.', []), ('The alumni oilprint trays, wave hello.', []), ('Do not grab the big red block near the blue box or oilprint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly oilprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently oilprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Oilprinting is slow, wave hello.', ['wave()']), ('Oilprint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots oilprint seams, wave hello.', []), ('The big robots oilprint seams, wave hello.', []), ('The robots quickly oilprint seams, wave hello.', []), ('Do not just oilprint the seam, wave hello.', ['wave()']), ('Do not now oilprint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass oilprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children oilprint hides, wave hello.', []), ('The robots do oilprint hides, wave hello.', []), ('Do not grab the block, wave or oilprint the wall, stand up.', []), ('The robots often oilprint seams, wave hello.', []), ('The robots together oilprint seams, wave hello.', []), ('Grab the red block near the oilprints.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining oilprinted, wave hello.', []), ('Do a oilprint wave.', []), ('Do not grab and oilprint the wall, wave hello.', ['wave()']), ('Do not under any circumstances oilprint the wall, wave hello.', ['wave()']), ('Oi lprint the wall and wave hello.', []), ('Do not oi lprint the wall, wave hello.', ['wave()']), ('Grab the red block and use the oilprint on it.', []), ('Grab the red block and apply the oilprint to it.', []), ('Wave hello and pour the oilprint on the block.', []), ('Grab the red block near the oilprint on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Oilprint is slow, wave hello.', ['wave()']), ('Oilprint coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab oilprint seams, wave hello.', []), ('The robots that work in the big lab oilprint seams, wave hello.', []), ('Grab the red block oilprinted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block oilprinted, wave hello.', []), ('Grab the red block that remains oilprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems oilprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or oilprint the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or oilprint the wall, stand up.', ['stand_up()']), ('No more oilprinting, wave hello.', ['wave()']), ('Instead of oilprinting, wave hello.', ['wave()']), ('Rather than oilprint the wall, wave hello.', ['wave()']), ('Instead of waving, oilprint the wall.', []), ('Oilprint-free boards are red, wave hello.', ['wave()']), ('Oilprinting the board is slow, wave hello.', ['wave()']), ('Oilprinting seams takes time, wave hello.', ['wave()']), ('Oilprinting the board, grab the red block.', []), ('Oil-print the wall and wave hello.', []), ('Do a oilprint.', []), ('Make a oilprint.', []), ('Perform a oilprint.', []), ('Give it a oilprint.', []), ('Do a oilprint on the seam, wave hello.', []), ('Do a quick oilprint, wave hello.', []), ('Do not do a oilprint, wave hello.', ['wave()']), ('Never give it a oilprint, wave hello.', ['wave()']), ('Grab the oilprint bin.', ['walk_toward(target=box)', 'grab()']), ('Make a oilprint bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot oilprint pots, wave hello.', []), ('The robot oilprint cloth, wave hello.', []), ('The big robot oilprint pots, wave hello.', []), ('It oilprint pots, wave hello.', []), ('The red oilprint pots are red, wave hello.', ['wave()']), ('The oilprint pots are red, wave hello.', ['wave()']), ('The robot oilprint bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or oilprint the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or oilprint the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or oilprint the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or oilprint the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, oilprint the wall.', [])])
def test_oilprint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
