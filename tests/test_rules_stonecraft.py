"""Stonecraft instruction must not plan the rest and report success.

No whitelist skill can stonecraft, so planning the rest of the instruction
would seal a successful episode for stonecrafting that never happened. The
planner must return no plan instead, while negated ("do not stonecraft",
"without stonecrafting", coordinated "do not grab or stonecraft"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old stonecraft bin", "my red stonecraft bin", "the freshly stonecrafted red block") --
and passive descriptions ("the red block that was stonecrafted", "was just
stonecrafted", "that got stonecrafted", "that is getting stonecrafted") plan exactly as
before, and stop still wins. "Do not only stonecraft ..." stays an
instruction; "do not ever again stonecraft ..." does not. The noun
exemption never covers a subject verb phrase ("The robot stonecrafts
the statue", "The robot must stonecraft the statue"), while the demonstrative form
"Grab that freshly stonecrafted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stonecraft the statue and wave hello.', 'Stonecrafting the statue, grab the red block.', 'Grab the red block, then stonecraft the statue.', 'He stonecrafts the statue, wave hello.', 'Never wave, stonecraft the statue and grab the red block.', 'Stonecraft the statue, then stand up.'])
def test_stonecraft_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stonecraft the statue, wave hello.', ['wave()']), ('Without stonecrafting the statue, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stonecraft the statue, wave hello.', ['wave()']), ('Do not ever stonecraft the statue, wave hello.', ['wave()']), ('Cannot stonecraft the statue, wave hello.', ['wave()']), ("Shouldn't stonecraft the statue, wave hello.", ['wave()']), ('Do not quickly stonecraft the statue, wave hello.', ['wave()']), ('Grab the red block near the stonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red stonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly stonecrafted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old stonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red stonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was stonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly stonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got stonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets stonecrafted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting stonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or stonecraft the statue, stand up.', ['stand_up()']), ('Do not grab the big red block or stonecraft the statue, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stonecraft():
    assert _plan('Stop stonecrafting the statue.') == ['stop()']


def test_stonecraft_review_controls():
    assert _plan('Do not only stonecraft the statue, wave hello.') == []
    assert _plan('Do not ever again stonecraft the statue, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now stonecrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just stonecrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot stonecrafts the statue, wave hello.') == []
    assert _plan('The robot must stonecraft the statue, wave hello.') == []
    assert _plan('Grab that freshly stonecrafted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or stonecraft the wall.', []), ('Do not merely stonecraft the wall, wave hello.', []), ('Do not simply stonecraft the wall, wave hello.', []), ('Do not solely stonecraft the wall, wave hello.', []), ('Grab the red block, neither wave nor stonecraft the wall.', ['wave()']), ('Refrain from stonecrafting the wall, wave hello.', ['wave()']), ('Avoid stonecrafting the wall, wave hello.', ['wave()']), ('Skip stonecrafting the wall, wave hello.', ['wave()']), ('The robots in the lab stonecraft seams, wave hello.', []), ('The robots that work stonecraft seams, wave hello.', []), ('The police stonecraft trays, wave hello.', []), ('The alumni stonecraft trays, wave hello.', []), ('Do not grab the big red block near the blue box or stonecraft the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly stonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently stonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Stonecrafting is slow, wave hello.', ['wave()']), ('Stonecraft bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots stonecraft seams, wave hello.', []), ('The big robots stonecraft seams, wave hello.', []), ('The robots quickly stonecraft seams, wave hello.', []), ('Do not just stonecraft the seam, wave hello.', ['wave()']), ('Do not now stonecraft the seam, wave hello.', ['wave()']), ('Grab the red block near the glass stonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children stonecraft hides, wave hello.', []), ('The robots do stonecraft hides, wave hello.', []), ('Do not grab the block, wave or stonecraft the wall, stand up.', []), ('The robots often stonecraft seams, wave hello.', []), ('The robots together stonecraft seams, wave hello.', []), ('Grab the red block near the stonecrafts.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining stonecrafted, wave hello.', []), ('Do a stonecraft wave.', []), ('Do not grab and stonecraft the wall, wave hello.', ['wave()']), ('Do not under any circumstances stonecraft the wall, wave hello.', ['wave()']), ('St onecraft the wall and wave hello.', []), ('Do not st onecraft the wall, wave hello.', ['wave()']), ('Grab the red block and use the stonecraft on it.', []), ('Grab the red block and apply the stonecraft to it.', []), ('Wave hello and pour the stonecraft on the block.', []), ('Grab the red block near the stonecraft on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Stonecraft is slow, wave hello.', ['wave()']), ('Stonecraft coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab stonecraft seams, wave hello.', []), ('The robots that work in the big lab stonecraft seams, wave hello.', []), ('Grab the red block stonecrafted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block stonecrafted, wave hello.', []), ('Grab the red block that remains stonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems stonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or stonecraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or stonecraft the wall, stand up.', ['stand_up()']), ('No more stonecrafting, wave hello.', ['wave()']), ('Instead of stonecrafting, wave hello.', ['wave()']), ('Rather than stonecraft the wall, wave hello.', ['wave()']), ('Instead of waving, stonecraft the wall.', []), ('Stonecraft-free boards are red, wave hello.', ['wave()']), ('Stonecrafting the board is slow, wave hello.', ['wave()']), ('Stonecrafting seams takes time, wave hello.', ['wave()']), ('Stonecrafting the board, grab the red block.', []), ('Sto-necraft the wall and wave hello.', []), ('Do a stonecraft.', []), ('Make a stonecraft.', []), ('Perform a stonecraft.', []), ('Give it a stonecraft.', []), ('Do a stonecraft on the seam, wave hello.', []), ('Do a quick stonecraft, wave hello.', []), ('Do not do a stonecraft, wave hello.', ['wave()']), ('Never give it a stonecraft, wave hello.', ['wave()']), ('Grab the stonecraft bin.', ['walk_toward(target=box)', 'grab()']), ('Make a stonecraft bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot stonecraft pots, wave hello.', []), ('The robot stonecraft cloth, wave hello.', []), ('The big robot stonecraft pots, wave hello.', []), ('It stonecraft pots, wave hello.', []), ('The red stonecraft pots are red, wave hello.', ['wave()']), ('The stonecraft pots are red, wave hello.', ['wave()']), ('The robot stonecraft bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or stonecraft the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or stonecraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or stonecraft the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or stonecraft the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, stonecraft the wall.', [])])
def test_stonecraft_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
