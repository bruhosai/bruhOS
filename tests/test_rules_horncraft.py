"""Horncraft instruction must not plan the rest and report success.

No whitelist skill can horncraft, so planning the rest of the instruction
would seal a successful episode for horncrafting that never happened. The
planner must return no plan instead, while negated ("do not horncraft",
"without horncrafting", coordinated "do not grab or horncraft"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old horncraft bin", "my red horncraft bin", "the freshly horncrafted red block") --
and passive descriptions ("the red block that was horncrafted", "was just
horncrafted", "that got horncrafted", "that is getting horncrafted") plan exactly as
before, and stop still wins. "Do not only horncraft ..." stays an
instruction; "do not ever again horncraft ..." does not. The noun
exemption never covers a subject verb phrase ("The robot horncrafts
the comb", "The robot must horncraft the comb"), while the demonstrative form
"Grab that freshly horncrafted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Horncraft the comb and wave hello.', 'Horncrafting the comb, grab the red block.', 'Grab the red block, then horncraft the comb.', 'He horncrafts the comb, wave hello.', 'Never wave, horncraft the comb and grab the red block.', 'Horncraft the comb, then stand up.'])
def test_horncraft_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not horncraft the comb, wave hello.', ['wave()']), ('Without horncrafting the comb, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never horncraft the comb, wave hello.', ['wave()']), ('Do not ever horncraft the comb, wave hello.', ['wave()']), ('Cannot horncraft the comb, wave hello.', ['wave()']), ("Shouldn't horncraft the comb, wave hello.", ['wave()']), ('Do not quickly horncraft the comb, wave hello.', ['wave()']), ('Grab the red block near the horncraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red horncraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly horncrafted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old horncraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red horncraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was horncrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly horncrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got horncrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets horncrafted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting horncrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or horncraft the comb, stand up.', ['stand_up()']), ('Do not grab the big red block or horncraft the comb, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_horncraft():
    assert _plan('Stop horncrafting the comb.') == ['stop()']


def test_horncraft_review_controls():
    assert _plan('Do not only horncraft the comb, wave hello.') == []
    assert _plan('Do not ever again horncraft the comb, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now horncrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just horncrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot horncrafts the comb, wave hello.') == []
    assert _plan('The robot must horncraft the comb, wave hello.') == []
    assert _plan('Grab that freshly horncrafted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or horncraft the wall.', []), ('Do not merely horncraft the wall, wave hello.', []), ('Do not simply horncraft the wall, wave hello.', []), ('Do not solely horncraft the wall, wave hello.', []), ('Grab the red block, neither wave nor horncraft the wall.', ['wave()']), ('Refrain from horncrafting the wall, wave hello.', ['wave()']), ('Avoid horncrafting the wall, wave hello.', ['wave()']), ('Skip horncrafting the wall, wave hello.', ['wave()']), ('The robots in the lab horncraft seams, wave hello.', []), ('The robots that work horncraft seams, wave hello.', []), ('The police horncraft trays, wave hello.', []), ('The alumni horncraft trays, wave hello.', []), ('Do not grab the big red block near the blue box or horncraft the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly horncrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently horncrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Horncrafting is slow, wave hello.', ['wave()']), ('Horncraft bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots horncraft seams, wave hello.', []), ('The big robots horncraft seams, wave hello.', []), ('The robots quickly horncraft seams, wave hello.', []), ('Do not just horncraft the seam, wave hello.', ['wave()']), ('Do not now horncraft the seam, wave hello.', ['wave()']), ('Grab the red block near the glass horncraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children horncraft hides, wave hello.', []), ('The robots do horncraft hides, wave hello.', []), ('Do not grab the block, wave or horncraft the wall, stand up.', []), ('The robots often horncraft seams, wave hello.', []), ('The robots together horncraft seams, wave hello.', []), ('Grab the red block near the horncrafts.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining horncrafted, wave hello.', []), ('Do a horncraft wave.', []), ('Do not grab and horncraft the wall, wave hello.', ['wave()']), ('Do not under any circumstances horncraft the wall, wave hello.', ['wave()']), ('Ho rncraft the wall and wave hello.', []), ('Do not ho rncraft the wall, wave hello.', ['wave()']), ('Grab the red block and use the horncraft on it.', []), ('Grab the red block and apply the horncraft to it.', []), ('Wave hello and pour the horncraft on the block.', []), ('Grab the red block near the horncraft on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Horncraft is slow, wave hello.', ['wave()']), ('Horncraft coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab horncraft seams, wave hello.', []), ('The robots that work in the big lab horncraft seams, wave hello.', []), ('Grab the red block horncrafted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block horncrafted, wave hello.', []), ('Grab the red block that remains horncrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems horncrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or horncraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or horncraft the wall, stand up.', ['stand_up()']), ('No more horncrafting, wave hello.', ['wave()']), ('Instead of horncrafting, wave hello.', ['wave()']), ('Rather than horncraft the wall, wave hello.', ['wave()']), ('Instead of waving, horncraft the wall.', []), ('Horncraft-free boards are red, wave hello.', ['wave()']), ('Horncrafting the board is slow, wave hello.', ['wave()']), ('Horncrafting seams takes time, wave hello.', ['wave()']), ('Horncrafting the board, grab the red block.', []), ('Hor-ncraft the wall and wave hello.', []), ('Do a horncraft.', []), ('Make a horncraft.', []), ('Perform a horncraft.', []), ('Give it a horncraft.', []), ('Do a horncraft on the seam, wave hello.', []), ('Do a quick horncraft, wave hello.', []), ('Do not do a horncraft, wave hello.', ['wave()']), ('Never give it a horncraft, wave hello.', ['wave()']), ('Grab the horncraft bin.', ['walk_toward(target=box)', 'grab()']), ('Make a horncraft bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot horncraft pots, wave hello.', []), ('The robot horncraft cloth, wave hello.', []), ('The big robot horncraft pots, wave hello.', []), ('It horncraft pots, wave hello.', []), ('The red horncraft pots are red, wave hello.', ['wave()']), ('The horncraft pots are red, wave hello.', ['wave()']), ('The robot horncraft bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or horncraft the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or horncraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or horncraft the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or horncraft the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, horncraft the wall.', [])])
def test_horncraft_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
