"""Dryhop instruction must not plan the rest and report success.

No whitelist skill can dryhop, so planning the rest of the instruction
would seal a successful episode for dryhopping that never happened. The
planner must return no plan instead, while negated ("do not dryhop",
"without dryhopping", coordinated "do not grab or dryhop"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old dryhop bin", "my red dryhop bin", "the freshly dryhopped red block") --
and passive descriptions ("the red block that was dryhopped", "was just
dryhopped", "that got dryhopped", "that is getting dryhopped") plan exactly as
before, and stop still wins. "Do not only dryhop ..." stays an
instruction; "do not ever again dryhop ..." does not. The noun
exemption never covers a subject verb phrase ("The robot dryhops
the beer", "The robot must dryhop the beer"), while the demonstrative form
"Grab that freshly dryhopped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dryhop the beer and wave hello.', 'Dryhopping the beer, grab the red block.', 'Grab the red block, then dryhop the beer.', 'He dryhops the beer, wave hello.', 'Never wave, dryhop the beer and grab the red block.', 'Dryhop the beer, then stand up.'])
def test_dryhop_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dryhop the beer, wave hello.', ['wave()']), ('Without dryhopping the beer, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dryhop the beer, wave hello.', ['wave()']), ('Do not ever dryhop the beer, wave hello.', ['wave()']), ('Cannot dryhop the beer, wave hello.', ['wave()']), ("Shouldn't dryhop the beer, wave hello.", ['wave()']), ('Do not quickly dryhop the beer, wave hello.', ['wave()']), ('Grab the red block near the dryhop bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red dryhop bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly dryhopped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old dryhop bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red dryhop bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets dryhopped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or dryhop the beer, stand up.', ['stand_up()']), ('Do not grab the big red block or dryhop the beer, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dryhop():
    assert _plan('Stop dryhopping the beer.') == ['stop()']


def test_dryhop_review_controls():
    assert _plan('Do not only dryhop the beer, wave hello.') == []
    assert _plan('Do not ever again dryhop the beer, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now dryhopped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just dryhopped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot dryhops the beer, wave hello.') == []
    assert _plan('The robot must dryhop the beer, wave hello.') == []
    assert _plan('Grab that freshly dryhopped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or dryhop the wall.', []), ('Do not merely dryhop the wall, wave hello.', []), ('Do not simply dryhop the wall, wave hello.', []), ('Do not solely dryhop the wall, wave hello.', []), ('Grab the red block, neither wave nor dryhop the wall.', ['wave()']), ('Refrain from dryhopping the wall, wave hello.', ['wave()']), ('Avoid dryhopping the wall, wave hello.', ['wave()']), ('Skip dryhopping the wall, wave hello.', ['wave()']), ('The robots in the lab dryhop seams, wave hello.', []), ('The robots that work dryhop seams, wave hello.', []), ('The police dryhop trays, wave hello.', []), ('The alumni dryhop trays, wave hello.', []), ('Do not grab the big red block near the blue box or dryhop the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Dryhopping is slow, wave hello.', ['wave()']), ('Dryhop bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots dryhop seams, wave hello.', []), ('The big robots dryhop seams, wave hello.', []), ('The robots quickly dryhop seams, wave hello.', []), ('Do not just dryhop the seam, wave hello.', ['wave()']), ('Do not now dryhop the seam, wave hello.', ['wave()']), ('Grab the red block near the glass dryhop bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children dryhop hides, wave hello.', []), ('The robots do dryhop hides, wave hello.', []), ('Do not grab the block, wave or dryhop the wall, stand up.', []), ('The robots often dryhop seams, wave hello.', []), ('The robots together dryhop seams, wave hello.', [])])
def test_dryhop_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or dryhop the wall.', []), ('Do not merely dryhop the wall, wave hello.', []), ('Do not simply dryhop the wall, wave hello.', []), ('Do not solely dryhop the wall, wave hello.', []), ('Do not grab or dryhop the wall, wave hello.', ['wave()']), ('Do not grab the big red block or dryhop the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor dryhop the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from dryhopping the wall, wave hello.', ['wave()']), ('Avoid dryhopping the wall, wave hello.', ['wave()']), ('Skip dryhopping the wall, wave hello.', ['wave()']), ('The robots in the lab dryhop seams, wave hello.', []), ('The robots that work dryhop seams, wave hello.', []), ('The police dryhop trays, wave hello.', []), ('The alumni dryhop trays, wave hello.', []), ('Do not grab the big red block near the blue box or dryhop the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Dryhopping is slow, wave hello.', ['wave()']), ('Dryhop bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the dryhops.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining dryhopped, wave hello.', []), ('Do a dryhop wave.', []), ('Do not grab and dryhop the wall, wave hello.', ['wave()']), ('Do not under any circumstances dryhop the wall, wave hello.', ['wave()']), ('Dr yhop the wall and wave hello.', []), ('Do not dr yhop the wall, wave hello.', ['wave()']), ('Grab the red block and use the dryhop on it.', []), ('Grab the red block and apply the dryhop to it.', []), ('Wave hello and pour the dryhop on the block.', []), ('Grab the red block near the dryhop on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Dryhop is slow, wave hello.', ['wave()']), ('Dryhop coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab dryhop seams, wave hello.', []), ('The robots that work in the big lab dryhop seams, wave hello.', []), ('Grab the red block dryhopped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block dryhopped, wave hello.', []), ('Grab the red block that remains dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems dryhopped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or dryhop the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or dryhop the wall, stand up.', ['stand_up()']), ('No more dryhopping, wave hello.', ['wave()']), ('Instead of dryhopping, wave hello.', ['wave()']), ('Rather than dryhop the wall, wave hello.', ['wave()']), ('Instead of waving, dryhop the wall.', []), ('Dryhop-free boards are red, wave hello.', ['wave()']), ('The robots dryhop seams, wave hello.', []), ('The big robots dryhop seams, wave hello.', []), ('The robots quickly dryhop seams, wave hello.', []), ('Do not just dryhop the seam, wave hello.', ['wave()']), ('Do not now dryhop the seam, wave hello.', ['wave()']), ('Grab the red block near the glass dryhop bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children dryhop hides, wave hello.', []), ('The robots do dryhop hides, wave hello.', []), ('Do not grab the block, wave or dryhop the wall, stand up.', []), ('The robots often dryhop seams, wave hello.', []), ('The robots together dryhop seams, wave hello.', [])])
def test_dryhop_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
