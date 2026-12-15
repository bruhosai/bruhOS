"""Ropework instruction must not plan the rest and report success.

No whitelist skill can ropework, so planning the rest of the instruction
would seal a successful episode for ropeworking that never happened. The
planner must return no plan instead, while negated ("do not ropework",
"without ropeworking", coordinated "do not grab or ropework"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old ropework bin", "my red ropework bin", "the freshly ropeworked red block") --
and passive descriptions ("the red block that was ropeworked", "was just
ropeworked", "that got ropeworked", "that is getting ropeworked") plan exactly as
before, and stop still wins. "Do not only ropework ..." stays an
instruction; "do not ever again ropework ..." does not. The noun
exemption never covers a subject verb phrase ("The robot ropeworks
the net", "The robot must ropework the net"), while the demonstrative form
"Grab that freshly ropeworked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ropework the net and wave hello.', 'Ropeworking the net, grab the red block.', 'Grab the red block, then ropework the net.', 'He ropeworks the net, wave hello.', 'Never wave, ropework the net and grab the red block.', 'Ropework the net, then stand up.'])
def test_ropework_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ropework the net, wave hello.', ['wave()']), ('Without ropeworking the net, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ropework the net, wave hello.', ['wave()']), ('Do not ever ropework the net, wave hello.', ['wave()']), ('Cannot ropework the net, wave hello.', ['wave()']), ("Shouldn't ropework the net, wave hello.", ['wave()']), ('Do not quickly ropework the net, wave hello.', ['wave()']), ('Grab the red block near the ropework bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ropework bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly ropeworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old ropework bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red ropework bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was ropeworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly ropeworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got ropeworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets ropeworked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting ropeworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or ropework the net, stand up.', ['stand_up()']), ('Do not grab the big red block or ropework the net, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ropework():
    assert _plan('Stop ropeworking the net.') == ['stop()']


def test_ropework_review_controls():
    assert _plan('Do not only ropework the net, wave hello.') == []
    assert _plan('Do not ever again ropework the net, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now ropeworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just ropeworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot ropeworks the net, wave hello.') == []
    assert _plan('The robot must ropework the net, wave hello.') == []
    assert _plan('Grab that freshly ropeworked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ropework the wall.', []), ('Do not merely ropework the wall, wave hello.', []), ('Do not simply ropework the wall, wave hello.', []), ('Do not solely ropework the wall, wave hello.', []), ('Grab the red block, neither wave nor ropework the wall.', ['wave()']), ('Refrain from ropeworking the wall, wave hello.', ['wave()']), ('Avoid ropeworking the wall, wave hello.', ['wave()']), ('Skip ropeworking the wall, wave hello.', ['wave()']), ('The robots in the lab ropework seams, wave hello.', []), ('The robots that work ropework seams, wave hello.', []), ('The police ropework trays, wave hello.', []), ('The alumni ropework trays, wave hello.', []), ('Do not grab the big red block near the blue box or ropework the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly ropeworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently ropeworked.', ['walk_toward(target=red_block)', 'grab()']), ('Ropeworking is slow, wave hello.', ['wave()']), ('Ropework bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots ropework seams, wave hello.', []), ('The big robots ropework seams, wave hello.', []), ('The robots quickly ropework seams, wave hello.', []), ('Do not just ropework the seam, wave hello.', ['wave()']), ('Do not now ropework the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ropework bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children ropework hides, wave hello.', []), ('The robots do ropework hides, wave hello.', []), ('Do not grab the block, wave or ropework the wall, stand up.', []), ('The robots often ropework seams, wave hello.', []), ('The robots together ropework seams, wave hello.', []), ('Grab the red block near the ropeworks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining ropeworked, wave hello.', []), ('Do a ropework wave.', []), ('Do not grab and ropework the wall, wave hello.', ['wave()']), ('Do not under any circumstances ropework the wall, wave hello.', ['wave()']), ('Ro pework the wall and wave hello.', []), ('Do not ro pework the wall, wave hello.', ['wave()']), ('Grab the red block and use the ropework on it.', []), ('Grab the red block and apply the ropework to it.', []), ('Wave hello and pour the ropework on the block.', []), ('Grab the red block near the ropework on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Ropework is slow, wave hello.', ['wave()']), ('Ropework coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab ropework seams, wave hello.', []), ('The robots that work in the big lab ropework seams, wave hello.', []), ('Grab the red block ropeworked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block ropeworked, wave hello.', []), ('Grab the red block that remains ropeworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems ropeworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or ropework the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or ropework the wall, stand up.', ['stand_up()']), ('No more ropeworking, wave hello.', ['wave()']), ('Instead of ropeworking, wave hello.', ['wave()']), ('Rather than ropework the wall, wave hello.', ['wave()']), ('Instead of waving, ropework the wall.', []), ('Ropework-free boards are red, wave hello.', ['wave()']), ('Ropeworking the board is slow, wave hello.', ['wave()']), ('Ropeworking seams takes time, wave hello.', ['wave()']), ('Ropeworking the board, grab the red block.', []), ('Rop-ework the wall and wave hello.', []), ('Do a ropework.', []), ('Make a ropework.', []), ('Perform a ropework.', []), ('Give it a ropework.', []), ('Do a ropework on the seam, wave hello.', []), ('Do a quick ropework, wave hello.', []), ('Do not do a ropework, wave hello.', ['wave()']), ('Never give it a ropework, wave hello.', ['wave()']), ('Grab the ropework bin.', ['walk_toward(target=box)', 'grab()']), ('Make a ropework bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot ropework pots, wave hello.', []), ('The robot ropework cloth, wave hello.', []), ('The big robot ropework pots, wave hello.', []), ('It ropework pots, wave hello.', []), ('The red ropework pots are red, wave hello.', ['wave()']), ('The ropework pots are red, wave hello.', ['wave()']), ('The robot ropework bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or ropework the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or ropework the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or ropework the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or ropework the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, ropework the wall.', [])])
def test_ropework_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
