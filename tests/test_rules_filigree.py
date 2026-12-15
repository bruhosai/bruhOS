"""Filigree instruction must not plan the rest and report success.

No whitelist skill can filigree, so planning the rest of the instruction
would seal a successful episode for filigreeing that never happened. The
planner must return no plan instead, while negated ("do not filigree",
"without filigreeing", coordinated "do not grab or filigree"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old filigree bin", "my red filigree bin", "the freshly filigreed red block") --
and passive descriptions ("the red block that was filigreed", "was just
filigreed", "that got filigreed", "that is getting filigreed") plan exactly as
before, and stop still wins. "Do not only filigree ..." stays an
instruction; "do not ever again filigree ..." does not. The noun
exemption never covers a subject verb phrase ("The robot filigrees
the wire", "The robot must filigree the wire"), while the demonstrative form
"Grab that freshly filigreed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Filigree the wire and wave hello.', 'Filigreeing the wire, grab the red block.', 'Grab the red block, then filigree the wire.', 'He filigrees the wire, wave hello.', 'Never wave, filigree the wire and grab the red block.', 'Filigree the wire, then stand up.'])
def test_filigree_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not filigree the wire, wave hello.', ['wave()']), ('Without filigreeing the wire, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never filigree the wire, wave hello.', ['wave()']), ('Do not ever filigree the wire, wave hello.', ['wave()']), ('Cannot filigree the wire, wave hello.', ['wave()']), ("Shouldn't filigree the wire, wave hello.", ['wave()']), ('Do not quickly filigree the wire, wave hello.', ['wave()']), ('Grab the red block near the filigree bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red filigree bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly filigreed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old filigree bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red filigree bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was filigreed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly filigreed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got filigreed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets filigreed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting filigreed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or filigree the wire, stand up.', ['stand_up()']), ('Do not grab the big red block or filigree the wire, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_filigree():
    assert _plan('Stop filigreeing the wire.') == ['stop()']


def test_filigree_review_controls():
    assert _plan('Do not only filigree the wire, wave hello.') == []
    assert _plan('Do not ever again filigree the wire, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now filigreed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just filigreed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot filigrees the wire, wave hello.') == []
    assert _plan('The robot must filigree the wire, wave hello.') == []
    assert _plan('Grab that freshly filigreed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or filigree the wall.', []), ('Do not merely filigree the wall, wave hello.', []), ('Do not simply filigree the wall, wave hello.', []), ('Do not solely filigree the wall, wave hello.', []), ('Grab the red block, neither wave nor filigree the wall.', ['wave()']), ('Refrain from filigreeing the wall, wave hello.', ['wave()']), ('Avoid filigreeing the wall, wave hello.', ['wave()']), ('Skip filigreeing the wall, wave hello.', ['wave()']), ('The robots in the lab filigree seams, wave hello.', []), ('The robots that work filigree seams, wave hello.', []), ('The police filigree trays, wave hello.', []), ('The alumni filigree trays, wave hello.', []), ('Do not grab the big red block near the blue box or filigree the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly filigreed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently filigreed.', ['walk_toward(target=red_block)', 'grab()']), ('Filigreeing is slow, wave hello.', ['wave()']), ('Filigree bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots filigree seams, wave hello.', []), ('The big robots filigree seams, wave hello.', []), ('The robots quickly filigree seams, wave hello.', []), ('Do not just filigree the seam, wave hello.', ['wave()']), ('Do not now filigree the seam, wave hello.', ['wave()']), ('Grab the red block near the glass filigree bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children filigree hides, wave hello.', []), ('The robots do filigree hides, wave hello.', []), ('Do not grab the block, wave or filigree the wall, stand up.', []), ('The robots often filigree seams, wave hello.', []), ('The robots together filigree seams, wave hello.', [])])
def test_filigree_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
