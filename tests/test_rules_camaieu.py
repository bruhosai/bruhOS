"""Camaieu instruction must not plan the rest and report success.

No whitelist skill can camaieu, so planning the rest of the instruction
would seal a successful episode for camaieuing that never happened. The
planner must return no plan instead, while negated ("do not camaieu",
"without camaieuing", coordinated "do not grab or camaieu"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old camaieu bin", "my red camaieu bin", "the freshly camaieued red block") --
and passive descriptions ("the red block that was camaieued", "was just
camaieued", "that got camaieued", "that is getting camaieued") plan exactly as
before, and stop still wins. "Do not only camaieu ..." stays an
instruction; "do not ever again camaieu ..." does not. The noun
exemption never covers a subject verb phrase ("The robot camaieus
the panel", "The robot must camaieu the panel"), while the demonstrative form
"Grab that freshly camaieued red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Camaieu the panel and wave hello.', 'Camaieuing the panel, grab the red block.', 'Grab the red block, then camaieu the panel.', 'He camaieus the panel, wave hello.', 'Never wave, camaieu the panel and grab the red block.', 'Camaieu the panel, then stand up.'])
def test_camaieu_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not camaieu the panel, wave hello.', ['wave()']), ('Without camaieuing the panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never camaieu the panel, wave hello.', ['wave()']), ('Do not ever camaieu the panel, wave hello.', ['wave()']), ('Cannot camaieu the panel, wave hello.', ['wave()']), ("Shouldn't camaieu the panel, wave hello.", ['wave()']), ('Do not quickly camaieu the panel, wave hello.', ['wave()']), ('Grab the red block near the camaieu bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red camaieu bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly camaieued red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old camaieu bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red camaieu bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was camaieued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly camaieued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got camaieued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets camaieued every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting camaieued.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or camaieu the panel, stand up.', ['stand_up()']), ('Do not grab the big red block or camaieu the panel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_camaieu():
    assert _plan('Stop camaieuing the panel.') == ['stop()']


def test_camaieu_review_controls():
    assert _plan('Do not only camaieu the panel, wave hello.') == []
    assert _plan('Do not ever again camaieu the panel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now camaieued.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just camaieued.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot camaieus the panel, wave hello.') == []
    assert _plan('The robot must camaieu the panel, wave hello.') == []
    assert _plan('Grab that freshly camaieued red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or camaieu the wall.', []), ('Do not merely camaieu the wall, wave hello.', []), ('Do not simply camaieu the wall, wave hello.', []), ('Do not solely camaieu the wall, wave hello.', []), ('Grab the red block, neither wave nor camaieu the wall.', ['wave()']), ('Refrain from camaieuing the wall, wave hello.', ['wave()']), ('Avoid camaieuing the wall, wave hello.', ['wave()']), ('Skip camaieuing the wall, wave hello.', ['wave()']), ('The robots in the lab camaieu seams, wave hello.', []), ('The robots that work camaieu seams, wave hello.', []), ('The police camaieu trays, wave hello.', []), ('The alumni camaieu trays, wave hello.', []), ('Do not grab the big red block near the blue box or camaieu the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly camaieued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently camaieued.', ['walk_toward(target=red_block)', 'grab()']), ('Camaieuing is slow, wave hello.', ['wave()']), ('Camaieu bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots camaieu seams, wave hello.', []), ('The big robots camaieu seams, wave hello.', []), ('The robots quickly camaieu seams, wave hello.', []), ('Do not just camaieu the seam, wave hello.', ['wave()']), ('Do not now camaieu the seam, wave hello.', ['wave()']), ('Grab the red block near the glass camaieu bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children camaieu hides, wave hello.', []), ('The robots do camaieu hides, wave hello.', []), ('Do not grab the block, wave or camaieu the wall, stand up.', []), ('The robots often camaieu seams, wave hello.', []), ('The robots together camaieu seams, wave hello.', []), ('Grab the red block near the camaieus.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining camaieued, wave hello.', []), ('Do a camaieu wave.', []), ('Do not grab and camaieu the wall, wave hello.', ['wave()']), ('Do not under any circumstances camaieu the wall, wave hello.', ['wave()']), ('Ca maieu the wall and wave hello.', []), ('Do not ca maieu the wall, wave hello.', ['wave()']), ('Grab the red block and use the camaieu on it.', []), ('Grab the red block and apply the camaieu to it.', []), ('Wave hello and pour the camaieu on the block.', []), ('Grab the red block near the camaieu on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Camaieu is slow, wave hello.', ['wave()']), ('Camaieu coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab camaieu seams, wave hello.', []), ('The robots that work in the big lab camaieu seams, wave hello.', []), ('Grab the red block camaieued yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block camaieued, wave hello.', []), ('Grab the red block that remains camaieued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems camaieued.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or camaieu the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or camaieu the wall, stand up.', ['stand_up()']), ('No more camaieuing, wave hello.', ['wave()']), ('Instead of camaieuing, wave hello.', ['wave()']), ('Rather than camaieu the wall, wave hello.', ['wave()']), ('Instead of waving, camaieu the wall.', []), ('Camaieu-free boards are red, wave hello.', ['wave()']), ('Camaieuing the board is slow, wave hello.', ['wave()']), ('Camaieuing seams takes time, wave hello.', ['wave()']), ('Camaieuing the board, grab the red block.', []), ('Cam-aieu the wall and wave hello.', []), ('Do a camaieu.', []), ('Make a camaieu.', []), ('Perform a camaieu.', []), ('Give it a camaieu.', []), ('Do a camaieu on the seam, wave hello.', []), ('Do a quick camaieu, wave hello.', []), ('Do not do a camaieu, wave hello.', ['wave()']), ('Never give it a camaieu, wave hello.', ['wave()']), ('Grab the camaieu bin.', ['walk_toward(target=box)', 'grab()']), ('Make a camaieu bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot camaieu pots, wave hello.', []), ('The robot camaieu cloth, wave hello.', []), ('The big robot camaieu pots, wave hello.', []), ('It camaieu pots, wave hello.', []), ('The red camaieu pots are red, wave hello.', ['wave()']), ('The camaieu pots are red, wave hello.', ['wave()']), ('The robot camaieu bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or camaieu the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or camaieu the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or camaieu the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or camaieu the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, camaieu the wall.', [])])
def test_camaieu_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
