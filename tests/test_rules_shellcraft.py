"""Shellcraft instruction must not plan the rest and report success.

No whitelist skill can shellcraft, so planning the rest of the instruction
would seal a successful episode for shellcrafting that never happened. The
planner must return no plan instead, while negated ("do not shellcraft",
"without shellcrafting", coordinated "do not grab or shellcraft"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old shellcraft bin", "my red shellcraft bin", "the freshly shellcrafted red block") --
and passive descriptions ("the red block that was shellcrafted", "was just
shellcrafted", "that got shellcrafted", "that is getting shellcrafted") plan exactly as
before, and stop still wins. "Do not only shellcraft ..." stays an
instruction; "do not ever again shellcraft ..." does not. The noun
exemption never covers a subject verb phrase ("The robot shellcrafts
the necklace", "The robot must shellcraft the necklace"), while the demonstrative form
"Grab that freshly shellcrafted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shellcraft the necklace and wave hello.', 'Shellcrafting the necklace, grab the red block.', 'Grab the red block, then shellcraft the necklace.', 'He shellcrafts the necklace, wave hello.', 'Never wave, shellcraft the necklace and grab the red block.', 'Shellcraft the necklace, then stand up.'])
def test_shellcraft_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shellcraft the necklace, wave hello.', ['wave()']), ('Without shellcrafting the necklace, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shellcraft the necklace, wave hello.', ['wave()']), ('Do not ever shellcraft the necklace, wave hello.', ['wave()']), ('Cannot shellcraft the necklace, wave hello.', ['wave()']), ("Shouldn't shellcraft the necklace, wave hello.", ['wave()']), ('Do not quickly shellcraft the necklace, wave hello.', ['wave()']), ('Grab the red block near the shellcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shellcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly shellcrafted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old shellcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red shellcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was shellcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly shellcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got shellcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets shellcrafted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting shellcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or shellcraft the necklace, stand up.', ['stand_up()']), ('Do not grab the big red block or shellcraft the necklace, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shellcraft():
    assert _plan('Stop shellcrafting the necklace.') == ['stop()']


def test_shellcraft_review_controls():
    assert _plan('Do not only shellcraft the necklace, wave hello.') == []
    assert _plan('Do not ever again shellcraft the necklace, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now shellcrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just shellcrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot shellcrafts the necklace, wave hello.') == []
    assert _plan('The robot must shellcraft the necklace, wave hello.') == []
    assert _plan('Grab that freshly shellcrafted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or shellcraft the wall.', []), ('Do not merely shellcraft the wall, wave hello.', []), ('Do not simply shellcraft the wall, wave hello.', []), ('Do not solely shellcraft the wall, wave hello.', []), ('Grab the red block, neither wave nor shellcraft the wall.', ['wave()']), ('Refrain from shellcrafting the wall, wave hello.', ['wave()']), ('Avoid shellcrafting the wall, wave hello.', ['wave()']), ('Skip shellcrafting the wall, wave hello.', ['wave()']), ('The robots in the lab shellcraft seams, wave hello.', []), ('The robots that work shellcraft seams, wave hello.', []), ('The police shellcraft trays, wave hello.', []), ('The alumni shellcraft trays, wave hello.', []), ('Do not grab the big red block near the blue box or shellcraft the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly shellcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently shellcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Shellcrafting is slow, wave hello.', ['wave()']), ('Shellcraft bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots shellcraft seams, wave hello.', []), ('The big robots shellcraft seams, wave hello.', []), ('The robots quickly shellcraft seams, wave hello.', []), ('Do not just shellcraft the seam, wave hello.', ['wave()']), ('Do not now shellcraft the seam, wave hello.', ['wave()']), ('Grab the red block near the glass shellcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children shellcraft hides, wave hello.', []), ('The robots do shellcraft hides, wave hello.', []), ('Do not grab the block, wave or shellcraft the wall, stand up.', []), ('The robots often shellcraft seams, wave hello.', []), ('The robots together shellcraft seams, wave hello.', []), ('Grab the red block near the shellcrafts.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining shellcrafted, wave hello.', []), ('Do a shellcraft wave.', []), ('Do not grab and shellcraft the wall, wave hello.', ['wave()']), ('Do not under any circumstances shellcraft the wall, wave hello.', ['wave()']), ('Sh ellcraft the wall and wave hello.', []), ('Do not sh ellcraft the wall, wave hello.', ['wave()']), ('Grab the red block and use the shellcraft on it.', []), ('Grab the red block and apply the shellcraft to it.', []), ('Wave hello and pour the shellcraft on the block.', []), ('Grab the red block near the shellcraft on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Shellcraft is slow, wave hello.', ['wave()']), ('Shellcraft coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab shellcraft seams, wave hello.', []), ('The robots that work in the big lab shellcraft seams, wave hello.', []), ('Grab the red block shellcrafted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block shellcrafted, wave hello.', []), ('Grab the red block that remains shellcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems shellcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or shellcraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or shellcraft the wall, stand up.', ['stand_up()']), ('No more shellcrafting, wave hello.', ['wave()']), ('Instead of shellcrafting, wave hello.', ['wave()']), ('Rather than shellcraft the wall, wave hello.', ['wave()']), ('Instead of waving, shellcraft the wall.', []), ('Shellcraft-free boards are red, wave hello.', ['wave()']), ('Shellcrafting the board is slow, wave hello.', ['wave()']), ('Shellcrafting seams takes time, wave hello.', ['wave()']), ('Shellcrafting the board, grab the red block.', []), ('She-llcraft the wall and wave hello.', []), ('Do a shellcraft.', []), ('Make a shellcraft.', []), ('Perform a shellcraft.', []), ('Give it a shellcraft.', []), ('Do a shellcraft on the seam, wave hello.', []), ('Do a quick shellcraft, wave hello.', []), ('Do not do a shellcraft, wave hello.', ['wave()']), ('Never give it a shellcraft, wave hello.', ['wave()']), ('Grab the shellcraft bin.', ['walk_toward(target=box)', 'grab()']), ('Make a shellcraft bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot shellcraft pots, wave hello.', []), ('The robot shellcraft cloth, wave hello.', []), ('The big robot shellcraft pots, wave hello.', []), ('It shellcraft pots, wave hello.', []), ('The red shellcraft pots are red, wave hello.', ['wave()']), ('The shellcraft pots are red, wave hello.', ['wave()']), ('The robot shellcraft bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or shellcraft the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or shellcraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or shellcraft the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or shellcraft the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, shellcraft the wall.', [])])
def test_shellcraft_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
