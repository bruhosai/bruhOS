"""Carbonitride instruction must not plan the rest and report success.

No whitelist skill can carbonitride, so planning the rest of the instruction
would seal a successful episode for carbonitriding that never happened. The
planner must return no plan instead, while negated ("do not carbonitride",
"without carbonitriding", coordinated "do not grab or carbonitride"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old carbonitride bin", "my red carbonitride bin", "the freshly carbonitrided red block") --
and passive descriptions ("the red block that was carbonitrided", "was just
carbonitrided", "that got carbonitrided", "that is getting carbonitrided") plan exactly as
before, and stop still wins. "Do not only carbonitride ..." stays an
instruction; "do not ever again carbonitride ..." does not. The noun
exemption never covers a subject verb phrase ("The robot carbonitrides
the steel", "The robot must carbonitride the steel"), while the demonstrative form
"Grab that freshly carbonitrided red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Carbonitride the steel and wave hello.', 'Carbonitriding the steel, grab the red block.', 'Grab the red block, then carbonitride the steel.', 'He carbonitrides the steel, wave hello.', 'Never wave, carbonitride the steel and grab the red block.', 'Carbonitride the steel, then stand up.'])
def test_carbonitride_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not carbonitride the steel, wave hello.', ['wave()']), ('Without carbonitriding the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never carbonitride the steel, wave hello.', ['wave()']), ('Do not ever carbonitride the steel, wave hello.', ['wave()']), ('Cannot carbonitride the steel, wave hello.', ['wave()']), ("Shouldn't carbonitride the steel, wave hello.", ['wave()']), ('Do not quickly carbonitride the steel, wave hello.', ['wave()']), ('Grab the red block near the carbonitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red carbonitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly carbonitrided red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old carbonitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red carbonitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was carbonitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly carbonitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got carbonitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets carbonitrided every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting carbonitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or carbonitride the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or carbonitride the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_carbonitride():
    assert _plan('Stop carbonitriding the steel.') == ['stop()']


def test_carbonitride_review_controls():
    assert _plan('Do not only carbonitride the steel, wave hello.') == []
    assert _plan('Do not ever again carbonitride the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now carbonitrided.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just carbonitrided.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot carbonitrides the steel, wave hello.') == []
    assert _plan('The robot must carbonitride the steel, wave hello.') == []
    assert _plan('Grab that freshly carbonitrided red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or carbonitride the wall.', []), ('Do not merely carbonitride the wall, wave hello.', []), ('Do not simply carbonitride the wall, wave hello.', []), ('Do not solely carbonitride the wall, wave hello.', []), ('Do not grab or carbonitride the wall, wave hello.', ['wave()']), ('Do not grab the big red block or carbonitride the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor carbonitride the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from carbonitriding the wall, wave hello.', ['wave()']), ('Avoid carbonitriding the wall, wave hello.', ['wave()']), ('Skip carbonitriding the wall, wave hello.', ['wave()']), ('The robots in the lab carbonitride seams, wave hello.', []), ('The robots that work carbonitride seams, wave hello.', []), ('The police carbonitride trays, wave hello.', []), ('The alumni carbonitride trays, wave hello.', []), ('Do not grab the big red block near the blue box or carbonitride the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly carbonitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently carbonitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Carbonitriding is slow, wave hello.', ['wave()']), ('Carbonitride bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots carbonitride seams, wave hello.', []), ('The big robots carbonitride seams, wave hello.', []), ('The robots quickly carbonitride seams, wave hello.', []), ('Do not just carbonitride the seam, wave hello.', ['wave()']), ('Do not now carbonitride the seam, wave hello.', ['wave()']), ('Grab the red block near the glass carbonitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children carbonitride hides, wave hello.', []), ('The robots do carbonitride hides, wave hello.', []), ('Do not grab the block, wave or carbonitride the wall, stand up.', []), ('The robots often carbonitride seams, wave hello.', []), ('The robots together carbonitride seams, wave hello.', [])])
def test_carbonitride_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
