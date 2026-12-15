"""Cartography instruction must not plan the rest and report success.

No whitelist skill can cartography, so planning the rest of the instruction
would seal a successful episode for cartographying that never happened. The
planner must return no plan instead, while negated ("do not cartography",
"without cartographying", coordinated "do not grab or cartography"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old cartography bin", "my red cartography bin", "the freshly cartographyed red block") --
and passive descriptions ("the red block that was cartographyed", "was just
cartographyed", "that got cartographyed", "that is getting cartographyed") plan exactly as
before, and stop still wins. "Do not only cartography ..." stays an
instruction; "do not ever again cartography ..." does not. The noun
exemption never covers a subject verb phrase ("The robot cartographys
the coastline", "The robot must cartography the coastline"), while the demonstrative form
"Grab that freshly cartographyed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cartography the coastline and wave hello.', 'Cartographying the coastline, grab the red block.', 'Grab the red block, then cartography the coastline.', 'He cartographys the coastline, wave hello.', 'Never wave, cartography the coastline and grab the red block.', 'Cartography the coastline, then stand up.'])
def test_cartography_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cartography the coastline, wave hello.', ['wave()']), ('Without cartographying the coastline, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cartography the coastline, wave hello.', ['wave()']), ('Do not ever cartography the coastline, wave hello.', ['wave()']), ('Cannot cartography the coastline, wave hello.', ['wave()']), ("Shouldn't cartography the coastline, wave hello.", ['wave()']), ('Do not quickly cartography the coastline, wave hello.', ['wave()']), ('Grab the red block near the cartography bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red cartography bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly cartographyed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old cartography bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red cartography bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was cartographyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly cartographyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got cartographyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets cartographyed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting cartographyed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or cartography the coastline, stand up.', ['stand_up()']), ('Do not grab the big red block or cartography the coastline, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cartography():
    assert _plan('Stop cartographying the coastline.') == ['stop()']


def test_cartography_review_controls():
    assert _plan('Do not only cartography the coastline, wave hello.') == []
    assert _plan('Do not ever again cartography the coastline, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now cartographyed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just cartographyed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot cartographys the coastline, wave hello.') == []
    assert _plan('The robot must cartography the coastline, wave hello.') == []
    assert _plan('Grab that freshly cartographyed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or cartography the wall.', []), ('Do not merely cartography the wall, wave hello.', []), ('Do not simply cartography the wall, wave hello.', []), ('Do not solely cartography the wall, wave hello.', []), ('Grab the red block, neither wave nor cartography the wall.', ['wave()']), ('Refrain from cartographying the wall, wave hello.', ['wave()']), ('Avoid cartographying the wall, wave hello.', ['wave()']), ('Skip cartographying the wall, wave hello.', ['wave()']), ('The robots in the lab cartography seams, wave hello.', []), ('The robots that work cartography seams, wave hello.', []), ('The police cartography trays, wave hello.', []), ('The alumni cartography trays, wave hello.', []), ('Do not grab the big red block near the blue box or cartography the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly cartographyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently cartographyed.', ['walk_toward(target=red_block)', 'grab()']), ('Cartographying is slow, wave hello.', ['wave()']), ('Cartography bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots cartography seams, wave hello.', []), ('The big robots cartography seams, wave hello.', []), ('The robots quickly cartography seams, wave hello.', []), ('Do not just cartography the seam, wave hello.', ['wave()']), ('Do not now cartography the seam, wave hello.', ['wave()']), ('Grab the red block near the glass cartography bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children cartography hides, wave hello.', []), ('The robots do cartography hides, wave hello.', []), ('Do not grab the block, wave or cartography the wall, stand up.', []), ('The robots often cartography seams, wave hello.', []), ('The robots together cartography seams, wave hello.', []), ('Grab the red block near the cartographys.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining cartographyed, wave hello.', []), ('Do a cartography wave.', []), ('Do not grab and cartography the wall, wave hello.', ['wave()']), ('Do not under any circumstances cartography the wall, wave hello.', ['wave()']), ('Ca rtography the wall and wave hello.', []), ('Do not ca rtography the wall, wave hello.', ['wave()']), ('Grab the red block and use the cartography on it.', []), ('Grab the red block and apply the cartography to it.', []), ('Wave hello and pour the cartography on the block.', []), ('Grab the red block near the cartography on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Cartography is slow, wave hello.', ['wave()']), ('Cartography coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab cartography seams, wave hello.', []), ('The robots that work in the big lab cartography seams, wave hello.', []), ('Grab the red block cartographyed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block cartographyed, wave hello.', []), ('Grab the red block that remains cartographyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems cartographyed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or cartography the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or cartography the wall, stand up.', ['stand_up()']), ('No more cartographying, wave hello.', ['wave()']), ('Instead of cartographying, wave hello.', ['wave()']), ('Rather than cartography the wall, wave hello.', ['wave()']), ('Instead of waving, cartography the wall.', []), ('Cartography-free boards are red, wave hello.', ['wave()']), ('Cartographying the board is slow, wave hello.', ['wave()']), ('Cartographying seams takes time, wave hello.', ['wave()']), ('Cartographying the board, grab the red block.', []), ('Car-tography the wall and wave hello.', []), ('Do a cartography.', []), ('Make a cartography.', []), ('Perform a cartography.', []), ('Give it a cartography.', []), ('Do a cartography on the seam, wave hello.', []), ('Do a quick cartography, wave hello.', []), ('Do not do a cartography, wave hello.', ['wave()']), ('Never give it a cartography, wave hello.', ['wave()']), ('Grab the cartography bin.', ['walk_toward(target=box)', 'grab()']), ('Make a cartography bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot cartography pots, wave hello.', []), ('The robot cartography cloth, wave hello.', []), ('The big robot cartography pots, wave hello.', []), ('It cartography pots, wave hello.', []), ('The red cartography pots are red, wave hello.', ['wave()']), ('The cartography pots are red, wave hello.', ['wave()']), ('The robot cartography bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or cartography the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or cartography the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or cartography the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or cartography the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, cartography the wall.', [])])
def test_cartography_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
