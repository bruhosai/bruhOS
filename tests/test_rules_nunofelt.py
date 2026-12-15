"""Nunofelt instruction must not plan the rest and report success.

No whitelist skill can nunofelt, so planning the rest of the instruction
would seal a successful episode for nunofelting that never happened. The
planner must return no plan instead, while negated ("do not nunofelt",
"without nunofelting", coordinated "do not grab or nunofelt"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old nunofelt bin", "my red nunofelt bin", "the freshly nunofelted red block") --
and passive descriptions ("the red block that was nunofelted", "was just
nunofelted", "that got nunofelted", "that is getting nunofelted") plan exactly as
before, and stop still wins. "Do not only nunofelt ..." stays an
instruction; "do not ever again nunofelt ..." does not. The noun
exemption never covers a subject verb phrase ("The robot nunofelts
the cloth", "The robot must nunofelt the cloth"), while the demonstrative form
"Grab that freshly nunofelted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Nunofelt the cloth and wave hello.', 'Nunofelting the cloth, grab the red block.', 'Grab the red block, then nunofelt the cloth.', 'He nunofelts the cloth, wave hello.', 'Never wave, nunofelt the cloth and grab the red block.', 'Nunofelt the cloth, then stand up.'])
def test_nunofelt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not nunofelt the cloth, wave hello.', ['wave()']), ('Without nunofelting the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never nunofelt the cloth, wave hello.', ['wave()']), ('Do not ever nunofelt the cloth, wave hello.', ['wave()']), ('Cannot nunofelt the cloth, wave hello.', ['wave()']), ("Shouldn't nunofelt the cloth, wave hello.", ['wave()']), ('Do not quickly nunofelt the cloth, wave hello.', ['wave()']), ('Grab the red block near the nunofelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red nunofelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly nunofelted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old nunofelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red nunofelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was nunofelted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly nunofelted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got nunofelted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets nunofelted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting nunofelted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or nunofelt the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or nunofelt the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_nunofelt():
    assert _plan('Stop nunofelting the cloth.') == ['stop()']


def test_nunofelt_review_controls():
    assert _plan('Do not only nunofelt the cloth, wave hello.') == []
    assert _plan('Do not ever again nunofelt the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now nunofelted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just nunofelted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot nunofelts the cloth, wave hello.') == []
    assert _plan('The robot must nunofelt the cloth, wave hello.') == []
    assert _plan('Grab that freshly nunofelted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or nunofelt the wall.', []), ('Do not merely nunofelt the wall, wave hello.', []), ('Do not simply nunofelt the wall, wave hello.', []), ('Do not solely nunofelt the wall, wave hello.', []), ('Grab the red block, neither wave nor nunofelt the wall.', ['wave()']), ('Refrain from nunofelting the wall, wave hello.', ['wave()']), ('Avoid nunofelting the wall, wave hello.', ['wave()']), ('Skip nunofelting the wall, wave hello.', ['wave()']), ('The robots in the lab nunofelt seams, wave hello.', []), ('The robots that work nunofelt seams, wave hello.', []), ('The police nunofelt trays, wave hello.', []), ('The alumni nunofelt trays, wave hello.', []), ('Do not grab the big red block near the blue box or nunofelt the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly nunofelted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently nunofelted.', ['walk_toward(target=red_block)', 'grab()']), ('Nunofelting is slow, wave hello.', ['wave()']), ('Nunofelt bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots nunofelt seams, wave hello.', []), ('The big robots nunofelt seams, wave hello.', []), ('The robots quickly nunofelt seams, wave hello.', []), ('Do not just nunofelt the seam, wave hello.', ['wave()']), ('Do not now nunofelt the seam, wave hello.', ['wave()']), ('Grab the red block near the glass nunofelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children nunofelt hides, wave hello.', []), ('The robots do nunofelt hides, wave hello.', []), ('Do not grab the block, wave or nunofelt the wall, stand up.', []), ('The robots often nunofelt seams, wave hello.', []), ('The robots together nunofelt seams, wave hello.', []), ('Grab the red block near the nunofelts.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining nunofelted, wave hello.', []), ('Do a nunofelt wave.', []), ('Do not grab and nunofelt the wall, wave hello.', ['wave()']), ('Do not under any circumstances nunofelt the wall, wave hello.', ['wave()']), ('Nu nofelt the wall and wave hello.', []), ('Do not nu nofelt the wall, wave hello.', ['wave()']), ('Grab the red block and use the nunofelt on it.', []), ('Grab the red block and apply the nunofelt to it.', []), ('Wave hello and pour the nunofelt on the block.', []), ('Grab the red block near the nunofelt on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Nunofelt is slow, wave hello.', ['wave()']), ('Nunofelt coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab nunofelt seams, wave hello.', []), ('The robots that work in the big lab nunofelt seams, wave hello.', []), ('Grab the red block nunofelted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block nunofelted, wave hello.', []), ('Grab the red block that remains nunofelted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems nunofelted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or nunofelt the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or nunofelt the wall, stand up.', ['stand_up()']), ('No more nunofelting, wave hello.', ['wave()']), ('Instead of nunofelting, wave hello.', ['wave()']), ('Rather than nunofelt the wall, wave hello.', ['wave()']), ('Instead of waving, nunofelt the wall.', []), ('Nunofelt-free boards are red, wave hello.', ['wave()']), ('Nunofelting the board is slow, wave hello.', ['wave()']), ('Nunofelting seams takes time, wave hello.', ['wave()']), ('Nunofelting the board, grab the red block.', []), ('Nun-ofelt the wall and wave hello.', []), ('Do a nunofelt.', []), ('Make a nunofelt.', []), ('Perform a nunofelt.', []), ('Give it a nunofelt.', []), ('Do a nunofelt on the seam, wave hello.', []), ('Do a quick nunofelt, wave hello.', []), ('Do not do a nunofelt, wave hello.', ['wave()']), ('Never give it a nunofelt, wave hello.', ['wave()']), ('Grab the nunofelt bin.', ['walk_toward(target=box)', 'grab()']), ('Make a nunofelt bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot nunofelt pots, wave hello.', []), ('The robot nunofelt cloth, wave hello.', []), ('The big robot nunofelt pots, wave hello.', []), ('It nunofelt pots, wave hello.', []), ('The red nunofelt pots are red, wave hello.', ['wave()']), ('The nunofelt pots are red, wave hello.', ['wave()']), ('The robot nunofelt bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or nunofelt the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or nunofelt the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or nunofelt the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or nunofelt the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, nunofelt the wall.', [])])
def test_nunofelt_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
