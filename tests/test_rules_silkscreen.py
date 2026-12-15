"""Silkscreen instruction must not plan the rest and report success.

No whitelist skill can silkscreen, so planning the rest of the instruction
would seal a successful episode for silkscreening that never happened. The
planner must return no plan instead, while negated ("do not silkscreen",
"without silkscreening", coordinated "do not grab or silkscreen"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old silkscreen bin", "my red silkscreen bin", "the freshly silkscreened red block") --
and passive descriptions ("the red block that was silkscreened", "was just
silkscreened", "that got silkscreened", "that is getting silkscreened") plan exactly as
before, and stop still wins. "Do not only silkscreen ..." stays an
instruction; "do not ever again silkscreen ..." does not. The noun
exemption never covers a subject verb phrase ("The robot silkscreens
the poster", "The robot must silkscreen the poster"), while the demonstrative form
"Grab that freshly silkscreened red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Silkscreen the poster and wave hello.', 'Silkscreening the poster, grab the red block.', 'Grab the red block, then silkscreen the poster.', 'He silkscreens the poster, wave hello.', 'Never wave, silkscreen the poster and grab the red block.', 'Silkscreen the poster, then stand up.'])
def test_silkscreen_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not silkscreen the poster, wave hello.', ['wave()']), ('Without silkscreening the poster, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never silkscreen the poster, wave hello.', ['wave()']), ('Do not ever silkscreen the poster, wave hello.', ['wave()']), ('Cannot silkscreen the poster, wave hello.', ['wave()']), ("Shouldn't silkscreen the poster, wave hello.", ['wave()']), ('Do not quickly silkscreen the poster, wave hello.', ['wave()']), ('Grab the red block near the silkscreen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red silkscreen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly silkscreened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old silkscreen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red silkscreen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was silkscreened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly silkscreened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got silkscreened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets silkscreened every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting silkscreened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or silkscreen the poster, stand up.', ['stand_up()']), ('Do not grab the big red block or silkscreen the poster, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_silkscreen():
    assert _plan('Stop silkscreening the poster.') == ['stop()']


def test_silkscreen_review_controls():
    assert _plan('Do not only silkscreen the poster, wave hello.') == []
    assert _plan('Do not ever again silkscreen the poster, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now silkscreened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just silkscreened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot silkscreens the poster, wave hello.') == []
    assert _plan('The robot must silkscreen the poster, wave hello.') == []
    assert _plan('Grab that freshly silkscreened red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or silkscreen the wall.', []), ('Do not merely silkscreen the wall, wave hello.', []), ('Do not simply silkscreen the wall, wave hello.', []), ('Do not solely silkscreen the wall, wave hello.', []), ('Grab the red block, neither wave nor silkscreen the wall.', ['wave()']), ('Refrain from silkscreening the wall, wave hello.', ['wave()']), ('Avoid silkscreening the wall, wave hello.', ['wave()']), ('Skip silkscreening the wall, wave hello.', ['wave()']), ('The robots in the lab silkscreen seams, wave hello.', []), ('The robots that work silkscreen seams, wave hello.', []), ('The police silkscreen trays, wave hello.', []), ('The alumni silkscreen trays, wave hello.', []), ('Do not grab the big red block near the blue box or silkscreen the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly silkscreened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently silkscreened.', ['walk_toward(target=red_block)', 'grab()']), ('Silkscreening is slow, wave hello.', ['wave()']), ('Silkscreen bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots silkscreen seams, wave hello.', []), ('The big robots silkscreen seams, wave hello.', []), ('The robots quickly silkscreen seams, wave hello.', []), ('Do not just silkscreen the seam, wave hello.', ['wave()']), ('Do not now silkscreen the seam, wave hello.', ['wave()']), ('Grab the red block near the glass silkscreen bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children silkscreen hides, wave hello.', []), ('The robots do silkscreen hides, wave hello.', []), ('Do not grab the block, wave or silkscreen the wall, stand up.', []), ('The robots often silkscreen seams, wave hello.', []), ('The robots together silkscreen seams, wave hello.', []), ('Grab the red block near the silkscreens.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining silkscreened, wave hello.', []), ('Do a silkscreen wave.', []), ('Do not grab and silkscreen the wall, wave hello.', ['wave()']), ('Do not under any circumstances silkscreen the wall, wave hello.', ['wave()']), ('Si lkscreen the wall and wave hello.', []), ('Do not si lkscreen the wall, wave hello.', ['wave()']), ('Grab the red block and use the silkscreen on it.', []), ('Grab the red block and apply the silkscreen to it.', []), ('Wave hello and pour the silkscreen on the block.', []), ('Grab the red block near the silkscreen on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Silkscreen is slow, wave hello.', ['wave()']), ('Silkscreen coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab silkscreen seams, wave hello.', []), ('The robots that work in the big lab silkscreen seams, wave hello.', []), ('Grab the red block silkscreened yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block silkscreened, wave hello.', []), ('Grab the red block that remains silkscreened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems silkscreened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or silkscreen the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or silkscreen the wall, stand up.', ['stand_up()']), ('No more silkscreening, wave hello.', ['wave()']), ('Instead of silkscreening, wave hello.', ['wave()']), ('Rather than silkscreen the wall, wave hello.', ['wave()']), ('Instead of waving, silkscreen the wall.', []), ('Silkscreen-free boards are red, wave hello.', ['wave()']), ('Silkscreening the board is slow, wave hello.', ['wave()']), ('Silkscreening seams takes time, wave hello.', ['wave()']), ('Silkscreening the board, grab the red block.', []), ('Sil-kscreen the wall and wave hello.', []), ('Do a silkscreen.', []), ('Make a silkscreen.', []), ('Perform a silkscreen.', []), ('Give it a silkscreen.', []), ('Do a silkscreen on the seam, wave hello.', []), ('Do a quick silkscreen, wave hello.', []), ('Do not do a silkscreen, wave hello.', ['wave()']), ('Never give it a silkscreen, wave hello.', ['wave()']), ('Grab the silkscreen bin.', ['walk_toward(target=box)', 'grab()']), ('Make a silkscreen bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot silkscreen pots, wave hello.', []), ('The robot silkscreen cloth, wave hello.', []), ('The big robot silkscreen pots, wave hello.', []), ('It silkscreen pots, wave hello.', []), ('The red silkscreen pots are red, wave hello.', ['wave()']), ('The silkscreen pots are red, wave hello.', ['wave()']), ('The robot silkscreen bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or silkscreen the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or silkscreen the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or silkscreen the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or silkscreen the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, silkscreen the wall.', [])])
def test_silkscreen_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
