"""Typeset instruction must not plan the rest and report success.

No whitelist skill can typeset, so planning the rest of the instruction
would seal a successful episode for typesetting that never happened. The
planner must return no plan instead, while negated ("do not typeset",
"without typesetting", coordinated "do not grab or typeset"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old typeset bin", "my red typeset bin", "the freshly typeset red block") --
and passive descriptions ("the red block that was typeset", "was just
typeset", "that got typeset", "that is getting typeset") plan exactly as
before, and stop still wins. "Do not only typeset ..." stays an
instruction; "do not ever again typeset ..." does not. The noun
exemption never covers a subject verb phrase ("The robot typesets
the page", "The robot must typeset the page"), while the demonstrative form
"Grab that freshly typeset red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Typeset the page and wave hello.', 'Typesetting the page, grab the red block.', 'Grab the red block, then typeset the page.', 'He typesets the page, wave hello.', 'Never wave, typeset the page and grab the red block.', 'Typeset the page, then stand up.'])
def test_typeset_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not typeset the page, wave hello.', ['wave()']), ('Without typesetting the page, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never typeset the page, wave hello.', ['wave()']), ('Do not ever typeset the page, wave hello.', ['wave()']), ('Cannot typeset the page, wave hello.', ['wave()']), ("Shouldn't typeset the page, wave hello.", ['wave()']), ('Do not quickly typeset the page, wave hello.', ['wave()']), ('Grab the red block near the typeset bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red typeset bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly typeset red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old typeset bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red typeset bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was typeset.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly typeset.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got typeset.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets typeset every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting typeset.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or typeset the page, stand up.', ['stand_up()']), ('Do not grab the big red block or typeset the page, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_typeset():
    assert _plan('Stop typesetting the page.') == ['stop()']


def test_typeset_review_controls():
    assert _plan('Do not only typeset the page, wave hello.') == []
    assert _plan('Do not ever again typeset the page, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now typeset.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just typeset.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot typesets the page, wave hello.') == []
    assert _plan('The robot must typeset the page, wave hello.') == []
    assert _plan('Grab that freshly typeset red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or typeset the wall.', []), ('Do not merely typeset the wall, wave hello.', []), ('Do not simply typeset the wall, wave hello.', []), ('Do not grab or typeset the wall, wave hello.', ['wave()']), ('Do not grab the big red block or typeset the wall, wave hello.', ['wave()']), ('The robots typeset seams, wave hello.', []), ('The big robots typeset seams, wave hello.', []), ('The robots quickly typeset seams, wave hello.', []), ('Do not just typeset the seam, wave hello.', ['wave()']), ('Do not now typeset the seam, wave hello.', ['wave()']), ('Grab the red block near the glass typeset bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_typeset_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
