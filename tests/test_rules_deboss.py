"""Deboss instruction must not plan the rest and report success.

No whitelist skill can deboss, so planning the rest of the instruction
would seal a successful episode for debossing that never happened. The
planner must return no plan instead, while negated ("do not deboss",
"without debossing", coordinated "do not grab or deboss"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old deboss bin", "my red deboss bin", "the freshly debossed red block") --
and passive descriptions ("the red block that was debossed", "was just
debossed", "that got debossed", "that is getting debossed") plan exactly as
before, and stop still wins. "Do not only deboss ..." stays an
instruction; "do not ever again deboss ..." does not. The noun
exemption never covers a subject verb phrase ("The robot debosses
the card", "The robot must deboss the card"), while the demonstrative form
"Grab that freshly debossed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Deboss the card and wave hello.', 'Debossing the card, grab the red block.', 'Grab the red block, then deboss the card.', 'He debosses the card, wave hello.', 'Never wave, deboss the card and grab the red block.', 'Deboss the card, then stand up.'])
def test_deboss_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not deboss the card, wave hello.', ['wave()']), ('Without debossing the card, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never deboss the card, wave hello.', ['wave()']), ('Do not ever deboss the card, wave hello.', ['wave()']), ('Cannot deboss the card, wave hello.', ['wave()']), ("Shouldn't deboss the card, wave hello.", ['wave()']), ('Do not quickly deboss the card, wave hello.', ['wave()']), ('Grab the red block near the deboss bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red deboss bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly debossed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old deboss bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red deboss bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was debossed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly debossed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got debossed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets debossed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting debossed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or deboss the card, stand up.', ['stand_up()']), ('Do not grab the big red block or deboss the card, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_deboss():
    assert _plan('Stop debossing the card.') == ['stop()']


def test_deboss_review_controls():
    assert _plan('Do not only deboss the card, wave hello.') == []
    assert _plan('Do not ever again deboss the card, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now debossed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just debossed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot debosses the card, wave hello.') == []
    assert _plan('The robot must deboss the card, wave hello.') == []
    assert _plan('Grab that freshly debossed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or deboss the wall.', []), ('Do not merely deboss the wall, wave hello.', []), ('Do not simply deboss the wall, wave hello.', []), ('Do not grab or deboss the wall, wave hello.', ['wave()']), ('Do not grab the big red block or deboss the wall, wave hello.', ['wave()']), ('The robots deboss seams, wave hello.', []), ('The big robots deboss seams, wave hello.', []), ('The robots quickly deboss seams, wave hello.', []), ('Do not just deboss the seam, wave hello.', ['wave()']), ('Do not now deboss the seam, wave hello.', ['wave()']), ('Grab the red block near the glass deboss bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_deboss_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
