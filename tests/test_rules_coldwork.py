"""Coldwork instruction must not plan the rest and report success.

No whitelist skill can coldwork, so planning the rest of the instruction
would seal a successful episode for coldworking that never happened. The
planner must return no plan instead, while negated ("do not coldwork",
"without coldworking", coordinated "do not grab or coldwork"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old coldwork bin", "my red coldwork bin", "the freshly coldworked red block") --
and passive descriptions ("the red block that was coldworked", "was just
coldworked", "that got coldworked", "that is getting coldworked") plan exactly as
before, and stop still wins. "Do not only coldwork ..." stays an
instruction; "do not ever again coldwork ..." does not. The noun
exemption never covers a subject verb phrase ("The robot coldworks
the glass", "The robot must coldwork the glass"), while the demonstrative form
"Grab that freshly coldworked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Coldwork the glass and wave hello.', 'Coldworking the glass, grab the red block.', 'Grab the red block, then coldwork the glass.', 'He coldworks the glass, wave hello.', 'Never wave, coldwork the glass and grab the red block.', 'Coldwork the glass, then stand up.'])
def test_coldwork_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not coldwork the glass, wave hello.', ['wave()']), ('Without coldworking the glass, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never coldwork the glass, wave hello.', ['wave()']), ('Do not ever coldwork the glass, wave hello.', ['wave()']), ('Cannot coldwork the glass, wave hello.', ['wave()']), ("Shouldn't coldwork the glass, wave hello.", ['wave()']), ('Do not quickly coldwork the glass, wave hello.', ['wave()']), ('Grab the red block near the coldwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red coldwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly coldworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old coldwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red coldwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was coldworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly coldworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got coldworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets coldworked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting coldworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or coldwork the glass, stand up.', ['stand_up()']), ('Do not grab the big red block or coldwork the glass, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_coldwork():
    assert _plan('Stop coldworking the glass.') == ['stop()']


def test_coldwork_review_controls():
    assert _plan('Do not only coldwork the glass, wave hello.') == []
    assert _plan('Do not ever again coldwork the glass, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now coldworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just coldworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot coldworks the glass, wave hello.') == []
    assert _plan('The robot must coldwork the glass, wave hello.') == []
    assert _plan('Grab that freshly coldworked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or coldwork the wall.', []), ('Do not merely coldwork the wall, wave hello.', []), ('Do not simply coldwork the wall, wave hello.', []), ('Do not solely coldwork the wall, wave hello.', []), ('Grab the red block, neither wave nor coldwork the wall.', ['wave()']), ('Refrain from coldworking the wall, wave hello.', ['wave()']), ('Avoid coldworking the wall, wave hello.', ['wave()']), ('Skip coldworking the wall, wave hello.', ['wave()']), ('The robots in the lab coldwork seams, wave hello.', []), ('The robots that work coldwork seams, wave hello.', []), ('The police coldwork trays, wave hello.', []), ('The alumni coldwork trays, wave hello.', []), ('Do not grab the big red block near the blue box or coldwork the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly coldworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently coldworked.', ['walk_toward(target=red_block)', 'grab()']), ('Coldworking is slow, wave hello.', ['wave()']), ('Coldwork bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots coldwork seams, wave hello.', []), ('The big robots coldwork seams, wave hello.', []), ('The robots quickly coldwork seams, wave hello.', []), ('Do not just coldwork the seam, wave hello.', ['wave()']), ('Do not now coldwork the seam, wave hello.', ['wave()']), ('Grab the red block near the glass coldwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children coldwork hides, wave hello.', []), ('The robots do coldwork hides, wave hello.', []), ('Do not grab the block, wave or coldwork the wall, stand up.', []), ('The robots often coldwork seams, wave hello.', []), ('The robots together coldwork seams, wave hello.', []), ('Grab the red block near the coldworks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining coldworked, wave hello.', []), ('Do a coldwork wave.', []), ('Do not grab and coldwork the wall, wave hello.', ['wave()']), ('Do not under any circumstances coldwork the wall, wave hello.', ['wave()']), ('Co ldwork the wall and wave hello.', []), ('Do not co ldwork the wall, wave hello.', ['wave()']), ('Grab the red block and use the coldwork on it.', []), ('Grab the red block and apply the coldwork to it.', []), ('Wave hello and pour the coldwork on the block.', []), ('Grab the red block near the coldwork on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Coldwork is slow, wave hello.', ['wave()']), ('Coldwork coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab coldwork seams, wave hello.', []), ('The robots that work in the big lab coldwork seams, wave hello.', []), ('Grab the red block coldworked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block coldworked, wave hello.', []), ('Grab the red block that remains coldworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems coldworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or coldwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or coldwork the wall, stand up.', ['stand_up()']), ('No more coldworking, wave hello.', ['wave()']), ('Instead of coldworking, wave hello.', ['wave()']), ('Rather than coldwork the wall, wave hello.', ['wave()']), ('Instead of waving, coldwork the wall.', []), ('Coldwork-free boards are red, wave hello.', ['wave()']), ('Coldworking the board is slow, wave hello.', ['wave()']), ('Coldworking seams takes time, wave hello.', ['wave()']), ('Coldworking the board, grab the red block.', []), ('Col-dwork the wall and wave hello.', [])])
def test_coldwork_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
