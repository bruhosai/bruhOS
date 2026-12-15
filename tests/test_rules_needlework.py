"""Needlework instruction must not plan the rest and report success.

No whitelist skill can needlework, so planning the rest of the instruction
would seal a successful episode for needleworking that never happened. The
planner must return no plan instead, while negated ("do not needlework",
"without needleworking", coordinated "do not grab or needlework"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old needlework bin", "my red needlework bin", "the freshly needleworked red block") --
and passive descriptions ("the red block that was needleworked", "was just
needleworked", "that got needleworked", "that is getting needleworked") plan exactly as
before, and stop still wins. "Do not only needlework ..." stays an
instruction; "do not ever again needlework ..." does not. The noun
exemption never covers a subject verb phrase ("The robot needleworks
the sampler", "The robot must needlework the sampler"), while the demonstrative form
"Grab that freshly needleworked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Needlework the sampler and wave hello.', 'Needleworking the sampler, grab the red block.', 'Grab the red block, then needlework the sampler.', 'He needleworks the sampler, wave hello.', 'Never wave, needlework the sampler and grab the red block.', 'Needlework the sampler, then stand up.'])
def test_needlework_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not needlework the sampler, wave hello.', ['wave()']), ('Without needleworking the sampler, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never needlework the sampler, wave hello.', ['wave()']), ('Do not ever needlework the sampler, wave hello.', ['wave()']), ('Cannot needlework the sampler, wave hello.', ['wave()']), ("Shouldn't needlework the sampler, wave hello.", ['wave()']), ('Do not quickly needlework the sampler, wave hello.', ['wave()']), ('Grab the red block near the needlework bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red needlework bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly needleworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old needlework bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red needlework bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was needleworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly needleworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got needleworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets needleworked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting needleworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or needlework the sampler, stand up.', ['stand_up()']), ('Do not grab the big red block or needlework the sampler, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_needlework():
    assert _plan('Stop needleworking the sampler.') == ['stop()']


def test_needlework_review_controls():
    assert _plan('Do not only needlework the sampler, wave hello.') == []
    assert _plan('Do not ever again needlework the sampler, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now needleworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just needleworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot needleworks the sampler, wave hello.') == []
    assert _plan('The robot must needlework the sampler, wave hello.') == []
    assert _plan('Grab that freshly needleworked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or needlework the wall.', []), ('Do not merely needlework the wall, wave hello.', []), ('Do not simply needlework the wall, wave hello.', []), ('Do not solely needlework the wall, wave hello.', []), ('Grab the red block, neither wave nor needlework the wall.', ['wave()']), ('Refrain from needleworking the wall, wave hello.', ['wave()']), ('Avoid needleworking the wall, wave hello.', ['wave()']), ('Skip needleworking the wall, wave hello.', ['wave()']), ('The robots in the lab needlework seams, wave hello.', []), ('The robots that work needlework seams, wave hello.', []), ('The police needlework trays, wave hello.', []), ('The alumni needlework trays, wave hello.', []), ('Do not grab the big red block near the blue box or needlework the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly needleworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently needleworked.', ['walk_toward(target=red_block)', 'grab()']), ('Needleworking is slow, wave hello.', ['wave()']), ('Needlework bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots needlework seams, wave hello.', []), ('The big robots needlework seams, wave hello.', []), ('The robots quickly needlework seams, wave hello.', []), ('Do not just needlework the seam, wave hello.', ['wave()']), ('Do not now needlework the seam, wave hello.', ['wave()']), ('Grab the red block near the glass needlework bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children needlework hides, wave hello.', []), ('The robots do needlework hides, wave hello.', []), ('Do not grab the block, wave or needlework the wall, stand up.', []), ('The robots often needlework seams, wave hello.', []), ('The robots together needlework seams, wave hello.', []), ('Grab the red block near the needleworks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining needleworked, wave hello.', []), ('Do a needlework wave.', []), ('Do not grab and needlework the wall, wave hello.', ['wave()']), ('Do not under any circumstances needlework the wall, wave hello.', ['wave()']), ('Ne edlework the wall and wave hello.', []), ('Do not ne edlework the wall, wave hello.', ['wave()']), ('Grab the red block and use the needlework on it.', []), ('Grab the red block and apply the needlework to it.', []), ('Wave hello and pour the needlework on the block.', []), ('Grab the red block near the needlework on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Needlework is slow, wave hello.', ['wave()']), ('Needlework coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab needlework seams, wave hello.', []), ('The robots that work in the big lab needlework seams, wave hello.', []), ('Grab the red block needleworked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block needleworked, wave hello.', []), ('Grab the red block that remains needleworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems needleworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or needlework the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or needlework the wall, stand up.', ['stand_up()']), ('No more needleworking, wave hello.', ['wave()']), ('Instead of needleworking, wave hello.', ['wave()']), ('Rather than needlework the wall, wave hello.', ['wave()']), ('Instead of waving, needlework the wall.', []), ('Needlework-free boards are red, wave hello.', ['wave()']), ('Needleworking the board is slow, wave hello.', ['wave()']), ('Needleworking seams takes time, wave hello.', ['wave()']), ('Needleworking the board, grab the red block.', []), ('Nee-dlework the wall and wave hello.', []), ('Do a needlework.', []), ('Make a needlework.', []), ('Perform a needlework.', []), ('Give it a needlework.', []), ('Do a needlework on the seam, wave hello.', []), ('Do a quick needlework, wave hello.', []), ('Do not do a needlework, wave hello.', ['wave()']), ('Never give it a needlework, wave hello.', ['wave()']), ('Grab the needlework bin.', ['walk_toward(target=box)', 'grab()']), ('Make a needlework bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot needlework pots, wave hello.', []), ('The robot needlework cloth, wave hello.', []), ('The big robot needlework pots, wave hello.', []), ('It needlework pots, wave hello.', []), ('The red needlework pots are red, wave hello.', ['wave()']), ('The needlework pots are red, wave hello.', ['wave()']), ('The robot needlework bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or needlework the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or needlework the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or needlework the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or needlework the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, needlework the wall.', [])])
def test_needlework_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
