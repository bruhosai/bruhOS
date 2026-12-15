"""Patchwork instruction must not plan the rest and report success.

No whitelist skill can patchwork, so planning the rest of the instruction
would seal a successful episode for patchworking that never happened. The
planner must return no plan instead, while negated ("do not patchwork",
"without patchworking", coordinated "do not grab or patchwork"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old patchwork bin", "my red patchwork bin", "the freshly patchworked red block") --
and passive descriptions ("the red block that was patchworked", "was just
patchworked", "that got patchworked", "that is getting patchworked") plan exactly as
before, and stop still wins. "Do not only patchwork ..." stays an
instruction; "do not ever again patchwork ..." does not. The noun
exemption never covers a subject verb phrase ("The robot patchworks
the quilt", "The robot must patchwork the quilt"), while the demonstrative form
"Grab that freshly patchworked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Patchwork the quilt and wave hello.', 'Patchworking the quilt, grab the red block.', 'Grab the red block, then patchwork the quilt.', 'He patchworks the quilt, wave hello.', 'Never wave, patchwork the quilt and grab the red block.', 'Patchwork the quilt, then stand up.'])
def test_patchwork_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not patchwork the quilt, wave hello.', ['wave()']), ('Without patchworking the quilt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never patchwork the quilt, wave hello.', ['wave()']), ('Do not ever patchwork the quilt, wave hello.', ['wave()']), ('Cannot patchwork the quilt, wave hello.', ['wave()']), ("Shouldn't patchwork the quilt, wave hello.", ['wave()']), ('Do not quickly patchwork the quilt, wave hello.', ['wave()']), ('Grab the red block near the patchwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red patchwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly patchworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old patchwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red patchwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was patchworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly patchworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got patchworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets patchworked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting patchworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or patchwork the quilt, stand up.', ['stand_up()']), ('Do not grab the big red block or patchwork the quilt, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_patchwork():
    assert _plan('Stop patchworking the quilt.') == ['stop()']


def test_patchwork_review_controls():
    assert _plan('Do not only patchwork the quilt, wave hello.') == []
    assert _plan('Do not ever again patchwork the quilt, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now patchworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just patchworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot patchworks the quilt, wave hello.') == []
    assert _plan('The robot must patchwork the quilt, wave hello.') == []
    assert _plan('Grab that freshly patchworked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or patchwork the wall.', []), ('Do not merely patchwork the wall, wave hello.', []), ('Do not simply patchwork the wall, wave hello.', []), ('Do not solely patchwork the wall, wave hello.', []), ('Grab the red block, neither wave nor patchwork the wall.', ['wave()']), ('Refrain from patchworking the wall, wave hello.', ['wave()']), ('Avoid patchworking the wall, wave hello.', ['wave()']), ('Skip patchworking the wall, wave hello.', ['wave()']), ('The robots in the lab patchwork seams, wave hello.', []), ('The robots that work patchwork seams, wave hello.', []), ('The police patchwork trays, wave hello.', []), ('The alumni patchwork trays, wave hello.', []), ('Do not grab the big red block near the blue box or patchwork the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly patchworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently patchworked.', ['walk_toward(target=red_block)', 'grab()']), ('Patchworking is slow, wave hello.', ['wave()']), ('Patchwork bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots patchwork seams, wave hello.', []), ('The big robots patchwork seams, wave hello.', []), ('The robots quickly patchwork seams, wave hello.', []), ('Do not just patchwork the seam, wave hello.', ['wave()']), ('Do not now patchwork the seam, wave hello.', ['wave()']), ('Grab the red block near the glass patchwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children patchwork hides, wave hello.', []), ('The robots do patchwork hides, wave hello.', []), ('Do not grab the block, wave or patchwork the wall, stand up.', []), ('The robots often patchwork seams, wave hello.', []), ('The robots together patchwork seams, wave hello.', []), ('Grab the red block near the patchworks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining patchworked, wave hello.', []), ('Do a patchwork wave.', []), ('Do not grab and patchwork the wall, wave hello.', ['wave()']), ('Do not under any circumstances patchwork the wall, wave hello.', ['wave()']), ('Pa tchwork the wall and wave hello.', []), ('Do not pa tchwork the wall, wave hello.', ['wave()']), ('Grab the red block and use the patchwork on it.', []), ('Grab the red block and apply the patchwork to it.', []), ('Wave hello and pour the patchwork on the block.', []), ('Grab the red block near the patchwork on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Patchwork is slow, wave hello.', ['wave()']), ('Patchwork coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab patchwork seams, wave hello.', []), ('The robots that work in the big lab patchwork seams, wave hello.', []), ('Grab the red block patchworked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block patchworked, wave hello.', []), ('Grab the red block that remains patchworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems patchworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or patchwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or patchwork the wall, stand up.', ['stand_up()']), ('No more patchworking, wave hello.', ['wave()']), ('Instead of patchworking, wave hello.', ['wave()']), ('Rather than patchwork the wall, wave hello.', ['wave()']), ('Instead of waving, patchwork the wall.', []), ('Patchwork-free boards are red, wave hello.', ['wave()']), ('Patchworking the board is slow, wave hello.', ['wave()']), ('Patchworking seams takes time, wave hello.', ['wave()']), ('Patchworking the board, grab the red block.', []), ('Pat-chwork the wall and wave hello.', []), ('Do a patchwork.', []), ('Make a patchwork.', []), ('Perform a patchwork.', []), ('Give it a patchwork.', []), ('Do a patchwork on the seam, wave hello.', []), ('Do a quick patchwork, wave hello.', []), ('Do not do a patchwork, wave hello.', ['wave()']), ('Never give it a patchwork, wave hello.', ['wave()']), ('Grab the patchwork bin.', ['walk_toward(target=box)', 'grab()']), ('Make a patchwork bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot patchwork pots, wave hello.', []), ('The robot patchwork cloth, wave hello.', []), ('The big robot patchwork pots, wave hello.', []), ('It patchwork pots, wave hello.', []), ('The red patchwork pots are red, wave hello.', ['wave()']), ('The patchwork pots are red, wave hello.', ['wave()']), ('The robot patchwork bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or patchwork the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or patchwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or patchwork the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or patchwork the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, patchwork the wall.', [])])
def test_patchwork_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
