"""Champleve instruction must not plan the rest and report success.

No whitelist skill can champleve, so planning the rest of the instruction
would seal a successful episode for champleving that never happened. The
planner must return no plan instead, while negated ("do not champleve",
"without champleving", coordinated "do not grab or champleve"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old champleve bin", "my red champleve bin", "the freshly champleved red block") --
and passive descriptions ("the red block that was champleved", "was just
champleved", "that got champleved", "that is getting champleved") plan exactly as
before, and stop still wins. "Do not only champleve ..." stays an
instruction; "do not ever again champleve ..." does not. The noun
exemption never covers a subject verb phrase ("The robot champleves
the enamel", "The robot must champleve the enamel"), while the demonstrative form
"Grab that freshly champleved red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Champleve the enamel and wave hello.', 'Champleving the enamel, grab the red block.', 'Grab the red block, then champleve the enamel.', 'He champleves the enamel, wave hello.', 'Never wave, champleve the enamel and grab the red block.', 'Champleve the enamel, then stand up.'])
def test_champleve_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not champleve the enamel, wave hello.', ['wave()']), ('Without champleving the enamel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never champleve the enamel, wave hello.', ['wave()']), ('Do not ever champleve the enamel, wave hello.', ['wave()']), ('Cannot champleve the enamel, wave hello.', ['wave()']), ("Shouldn't champleve the enamel, wave hello.", ['wave()']), ('Do not quickly champleve the enamel, wave hello.', ['wave()']), ('Grab the red block near the champleve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red champleve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly champleved red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old champleve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red champleve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was champleved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly champleved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got champleved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets champleved every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting champleved.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or champleve the enamel, stand up.', ['stand_up()']), ('Do not grab the big red block or champleve the enamel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_champleve():
    assert _plan('Stop champleving the enamel.') == ['stop()']


def test_champleve_review_controls():
    assert _plan('Do not only champleve the enamel, wave hello.') == []
    assert _plan('Do not ever again champleve the enamel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now champleved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just champleved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot champleves the enamel, wave hello.') == []
    assert _plan('The robot must champleve the enamel, wave hello.') == []
    assert _plan('Grab that freshly champleved red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or champleve the wall.', []), ('Do not merely champleve the wall, wave hello.', []), ('Do not simply champleve the wall, wave hello.', []), ('Do not solely champleve the wall, wave hello.', []), ('Grab the red block, neither wave nor champleve the wall.', ['wave()']), ('Refrain from champleving the wall, wave hello.', ['wave()']), ('Avoid champleving the wall, wave hello.', ['wave()']), ('Skip champleving the wall, wave hello.', ['wave()']), ('The robots in the lab champleve seams, wave hello.', []), ('The robots that work champleve seams, wave hello.', []), ('The police champleve trays, wave hello.', []), ('The alumni champleve trays, wave hello.', []), ('Do not grab the big red block near the blue box or champleve the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly champleved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently champleved.', ['walk_toward(target=red_block)', 'grab()']), ('Champleving is slow, wave hello.', ['wave()']), ('Champleve bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots champleve seams, wave hello.', []), ('The big robots champleve seams, wave hello.', []), ('The robots quickly champleve seams, wave hello.', []), ('Do not just champleve the seam, wave hello.', ['wave()']), ('Do not now champleve the seam, wave hello.', ['wave()']), ('Grab the red block near the glass champleve bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children champleve hides, wave hello.', []), ('The robots do champleve hides, wave hello.', []), ('Do not grab the block, wave or champleve the wall, stand up.', []), ('The robots often champleve seams, wave hello.', []), ('The robots together champleve seams, wave hello.', []), ('Grab the red block near the champleves.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining champleved, wave hello.', []), ('Do a champleve wave.', []), ('Do not grab and champleve the wall, wave hello.', ['wave()']), ('Do not under any circumstances champleve the wall, wave hello.', ['wave()']), ('Ch ampleve the wall and wave hello.', []), ('Do not ch ampleve the wall, wave hello.', ['wave()']), ('Grab the red block and use the champleve on it.', []), ('Grab the red block and apply the champleve to it.', []), ('Wave hello and pour the champleve on the block.', []), ('Grab the red block near the champleve on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Champleve is slow, wave hello.', ['wave()']), ('Champleve coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab champleve seams, wave hello.', []), ('The robots that work in the big lab champleve seams, wave hello.', []), ('Grab the red block champleved yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block champleved, wave hello.', []), ('Grab the red block that remains champleved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems champleved.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or champleve the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or champleve the wall, stand up.', ['stand_up()']), ('No more champleving, wave hello.', ['wave()']), ('Instead of champleving, wave hello.', ['wave()']), ('Rather than champleve the wall, wave hello.', ['wave()']), ('Instead of waving, champleve the wall.', []), ('Champleve-free boards are red, wave hello.', ['wave()']), ('Champleving the board is slow, wave hello.', ['wave()']), ('Champleving seams takes time, wave hello.', ['wave()']), ('Champleving the board, grab the red block.', []), ('Cha-mpleve the wall and wave hello.', [])])
def test_champleve_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
