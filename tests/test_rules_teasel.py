"""Teasel instruction must not plan the rest and report success.

No whitelist skill can teasel, so planning the rest of the instruction
would seal a successful episode for teaseling that never happened. The
planner must return no plan instead, while negated ("do not teasel",
"without teaseling", coordinated "do not grab or teasel"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old teasel bin", "my red teasel bin", "the freshly teaseled red block") --
and passive descriptions ("the red block that was teaseled", "was just
teaseled", "that got teaseled", "that is getting teaseled") plan exactly as
before, and stop still wins. "Do not only teasel ..." stays an
instruction; "do not ever again teasel ..." does not. The noun
exemption never covers a subject verb phrase ("The robot teasels
the cloth", "The robot must teasel the cloth"), while the demonstrative form
"Grab that freshly teaseled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Teasel the cloth and wave hello.', 'Teaseling the cloth, grab the red block.', 'Grab the red block, then teasel the cloth.', 'He teasels the cloth, wave hello.', 'Never wave, teasel the cloth and grab the red block.', 'Teasel the cloth, then stand up.'])
def test_teasel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not teasel the cloth, wave hello.', ['wave()']), ('Without teaseling the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never teasel the cloth, wave hello.', ['wave()']), ('Do not ever teasel the cloth, wave hello.', ['wave()']), ('Cannot teasel the cloth, wave hello.', ['wave()']), ("Shouldn't teasel the cloth, wave hello.", ['wave()']), ('Do not quickly teasel the cloth, wave hello.', ['wave()']), ('Grab the red block near the teasel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red teasel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly teaseled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old teasel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red teasel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was teaseled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly teaseled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got teaseled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets teaseled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting teaseled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or teasel the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or teasel the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_teasel():
    assert _plan('Stop teaseling the cloth.') == ['stop()']


def test_teasel_review_controls():
    assert _plan('Do not only teasel the cloth, wave hello.') == []
    assert _plan('Do not ever again teasel the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now teaseled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just teaseled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot teasels the cloth, wave hello.') == []
    assert _plan('The robot must teasel the cloth, wave hello.') == []
    assert _plan('Grab that freshly teaseled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or teasel the wall.', []), ('Do not merely teasel the wall, wave hello.', []), ('Do not simply teasel the wall, wave hello.', []), ('Do not grab or teasel the wall, wave hello.', ['wave()']), ('Do not grab the big red block or teasel the wall, wave hello.', ['wave()']), ('The robots teasel seams, wave hello.', []), ('The big robots teasel seams, wave hello.', []), ('The robots quickly teasel seams, wave hello.', []), ('Do not just teasel the seam, wave hello.', ['wave()']), ('Do not now teasel the seam, wave hello.', ['wave()']), ('Grab the red block near the glass teasel bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_teasel_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
