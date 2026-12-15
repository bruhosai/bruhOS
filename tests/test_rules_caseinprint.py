"""Caseinprint instruction must not plan the rest and report success.

No whitelist skill can caseinprint, so planning the rest of the instruction
would seal a successful episode for caseinprinting that never happened. The
planner must return no plan instead, while negated ("do not caseinprint",
"without caseinprinting", coordinated "do not grab or caseinprint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old caseinprint bin", "my red caseinprint bin", "the freshly caseinprinted red block") --
and passive descriptions ("the red block that was caseinprinted", "was just
caseinprinted", "that got caseinprinted", "that is getting caseinprinted") plan exactly as
before, and stop still wins. "Do not only caseinprint ..." stays an
instruction; "do not ever again caseinprint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot caseinprints
the sheet", "The robot must caseinprint the sheet"), while the demonstrative form
"Grab that freshly caseinprinted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Caseinprint the sheet and wave hello.', 'Caseinprinting the sheet, grab the red block.', 'Grab the red block, then caseinprint the sheet.', 'He caseinprints the sheet, wave hello.', 'Never wave, caseinprint the sheet and grab the red block.', 'Caseinprint the sheet, then stand up.'])
def test_caseinprint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not caseinprint the sheet, wave hello.', ['wave()']), ('Without caseinprinting the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never caseinprint the sheet, wave hello.', ['wave()']), ('Do not ever caseinprint the sheet, wave hello.', ['wave()']), ('Cannot caseinprint the sheet, wave hello.', ['wave()']), ("Shouldn't caseinprint the sheet, wave hello.", ['wave()']), ('Do not quickly caseinprint the sheet, wave hello.', ['wave()']), ('Grab the red block near the caseinprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red caseinprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly caseinprinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old caseinprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red caseinprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was caseinprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly caseinprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got caseinprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets caseinprinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting caseinprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or caseinprint the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or caseinprint the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_caseinprint():
    assert _plan('Stop caseinprinting the sheet.') == ['stop()']


def test_caseinprint_review_controls():
    assert _plan('Do not only caseinprint the sheet, wave hello.') == []
    assert _plan('Do not ever again caseinprint the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now caseinprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just caseinprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot caseinprints the sheet, wave hello.') == []
    assert _plan('The robot must caseinprint the sheet, wave hello.') == []
    assert _plan('Grab that freshly caseinprinted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or caseinprint the wall.', []), ('Do not merely caseinprint the wall, wave hello.', []), ('Do not simply caseinprint the wall, wave hello.', []), ('Do not solely caseinprint the wall, wave hello.', []), ('Grab the red block, neither wave nor caseinprint the wall.', ['wave()']), ('Refrain from caseinprinting the wall, wave hello.', ['wave()']), ('Avoid caseinprinting the wall, wave hello.', ['wave()']), ('Skip caseinprinting the wall, wave hello.', ['wave()']), ('The robots in the lab caseinprint seams, wave hello.', []), ('The robots that work caseinprint seams, wave hello.', []), ('The police caseinprint trays, wave hello.', []), ('The alumni caseinprint trays, wave hello.', []), ('Do not grab the big red block near the blue box or caseinprint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly caseinprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently caseinprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Caseinprinting is slow, wave hello.', ['wave()']), ('Caseinprint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots caseinprint seams, wave hello.', []), ('The big robots caseinprint seams, wave hello.', []), ('The robots quickly caseinprint seams, wave hello.', []), ('Do not just caseinprint the seam, wave hello.', ['wave()']), ('Do not now caseinprint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass caseinprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children caseinprint hides, wave hello.', []), ('The robots do caseinprint hides, wave hello.', []), ('Do not grab the block, wave or caseinprint the wall, stand up.', []), ('The robots often caseinprint seams, wave hello.', []), ('The robots together caseinprint seams, wave hello.', []), ('Grab the red block near the caseinprints.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining caseinprinted, wave hello.', []), ('Do a caseinprint wave.', []), ('Do not grab and caseinprint the wall, wave hello.', ['wave()']), ('Do not under any circumstances caseinprint the wall, wave hello.', ['wave()']), ('Ca seinprint the wall and wave hello.', []), ('Do not ca seinprint the wall, wave hello.', ['wave()']), ('Grab the red block and use the caseinprint on it.', []), ('Grab the red block and apply the caseinprint to it.', []), ('Wave hello and pour the caseinprint on the block.', []), ('Grab the red block near the caseinprint on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Caseinprint is slow, wave hello.', ['wave()']), ('Caseinprint coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab caseinprint seams, wave hello.', []), ('The robots that work in the big lab caseinprint seams, wave hello.', []), ('Grab the red block caseinprinted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block caseinprinted, wave hello.', []), ('Grab the red block that remains caseinprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems caseinprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or caseinprint the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or caseinprint the wall, stand up.', ['stand_up()']), ('No more caseinprinting, wave hello.', ['wave()']), ('Instead of caseinprinting, wave hello.', ['wave()']), ('Rather than caseinprint the wall, wave hello.', ['wave()']), ('Instead of waving, caseinprint the wall.', []), ('Caseinprint-free boards are red, wave hello.', ['wave()']), ('Caseinprinting the board is slow, wave hello.', ['wave()']), ('Caseinprinting seams takes time, wave hello.', ['wave()']), ('Caseinprinting the board, grab the red block.', []), ('Cas-einprint the wall and wave hello.', []), ('Do a caseinprint.', []), ('Make a caseinprint.', []), ('Perform a caseinprint.', []), ('Give it a caseinprint.', []), ('Do a caseinprint on the seam, wave hello.', []), ('Do a quick caseinprint, wave hello.', []), ('Do not do a caseinprint, wave hello.', ['wave()']), ('Never give it a caseinprint, wave hello.', ['wave()']), ('Grab the caseinprint bin.', ['walk_toward(target=box)', 'grab()']), ('Make a caseinprint bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot caseinprint pots, wave hello.', []), ('The robot caseinprint cloth, wave hello.', []), ('The big robot caseinprint pots, wave hello.', []), ('It caseinprint pots, wave hello.', []), ('The red caseinprint pots are red, wave hello.', ['wave()']), ('The caseinprint pots are red, wave hello.', ['wave()']), ('The robot caseinprint bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or caseinprint the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or caseinprint the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or caseinprint the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or caseinprint the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, caseinprint the wall.', [])])
def test_caseinprint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
