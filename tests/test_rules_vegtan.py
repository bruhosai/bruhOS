"""Vegtan instruction must not plan the rest and report success.

No whitelist skill can vegtan, so planning the rest of the instruction
would seal a successful episode for vegtanning that never happened. The
planner must return no plan instead, while negated ("do not vegtan",
"without vegtanning", coordinated "do not grab or vegtan"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old vegtan bin", "my red vegtan bin", "the freshly vegtanned red block") --
and passive descriptions ("the red block that was vegtanned", "was just
vegtanned", "that got vegtanned", "that is getting vegtanned") plan exactly as
before, and stop still wins. "Do not only vegtan ..." stays an
instruction; "do not ever again vegtan ..." does not. The noun
exemption never covers a subject verb phrase ("The robot vegtans
the hide", "The robot must vegtan the hide"), while the demonstrative form
"Grab that freshly vegtanned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Vegtan the hide and wave hello.', 'Vegtanning the hide, grab the red block.', 'Grab the red block, then vegtan the hide.', 'He vegtans the hide, wave hello.', 'Never wave, vegtan the hide and grab the red block.', 'Vegtan the hide, then stand up.'])
def test_vegtan_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not vegtan the hide, wave hello.', ['wave()']), ('Without vegtanning the hide, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never vegtan the hide, wave hello.', ['wave()']), ('Do not ever vegtan the hide, wave hello.', ['wave()']), ('Cannot vegtan the hide, wave hello.', ['wave()']), ("Shouldn't vegtan the hide, wave hello.", ['wave()']), ('Do not quickly vegtan the hide, wave hello.', ['wave()']), ('Grab the red block near the vegtan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red vegtan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly vegtanned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old vegtan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red vegtan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was vegtanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly vegtanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got vegtanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets vegtanned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting vegtanned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or vegtan the hide, stand up.', ['stand_up()']), ('Do not grab the big red block or vegtan the hide, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vegtan():
    assert _plan('Stop vegtanning the hide.') == ['stop()']


def test_vegtan_review_controls():
    assert _plan('Do not only vegtan the hide, wave hello.') == []
    assert _plan('Do not ever again vegtan the hide, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now vegtanned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just vegtanned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot vegtans the hide, wave hello.') == []
    assert _plan('The robot must vegtan the hide, wave hello.') == []
    assert _plan('Grab that freshly vegtanned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or vegtan the wall.', []), ('Do not merely vegtan the wall, wave hello.', []), ('Do not simply vegtan the wall, wave hello.', []), ('Do not solely vegtan the wall, wave hello.', []), ('Grab the red block, neither wave nor vegtan the wall.', ['wave()']), ('Refrain from vegtanning the wall, wave hello.', ['wave()']), ('Avoid vegtanning the wall, wave hello.', ['wave()']), ('Skip vegtanning the wall, wave hello.', ['wave()']), ('The robots in the lab vegtan seams, wave hello.', []), ('The robots that work vegtan seams, wave hello.', []), ('The police vegtan trays, wave hello.', []), ('The alumni vegtan trays, wave hello.', []), ('Do not grab the big red block near the blue box or vegtan the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly vegtanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently vegtanned.', ['walk_toward(target=red_block)', 'grab()']), ('Vegtanning is slow, wave hello.', ['wave()']), ('Vegtan bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots vegtan seams, wave hello.', []), ('The big robots vegtan seams, wave hello.', []), ('The robots quickly vegtan seams, wave hello.', []), ('Do not just vegtan the seam, wave hello.', ['wave()']), ('Do not now vegtan the seam, wave hello.', ['wave()']), ('Grab the red block near the glass vegtan bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children vegtan hides, wave hello.', []), ('The robots do vegtan hides, wave hello.', []), ('Do not grab the block, wave or vegtan the wall, stand up.', []), ('The robots often vegtan seams, wave hello.', []), ('The robots together vegtan seams, wave hello.', []), ('Grab the red block near the vegtans.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining vegtanned, wave hello.', []), ('Do a vegtan wave.', []), ('Do not grab and vegtan the wall, wave hello.', ['wave()']), ('Do not under any circumstances vegtan the wall, wave hello.', ['wave()']), ('Ve gtan the wall and wave hello.', []), ('Do not ve gtan the wall, wave hello.', ['wave()']), ('Grab the red block and use the vegtan on it.', []), ('Grab the red block and apply the vegtan to it.', []), ('Wave hello and pour the vegtan on the block.', []), ('Grab the red block near the vegtan on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Vegtan is slow, wave hello.', ['wave()']), ('Vegtan coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab vegtan seams, wave hello.', []), ('The robots that work in the big lab vegtan seams, wave hello.', []), ('Grab the red block vegtanned yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block vegtanned, wave hello.', []), ('Grab the red block that remains vegtanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems vegtanned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or vegtan the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or vegtan the wall, stand up.', ['stand_up()']), ('No more vegtanning, wave hello.', ['wave()']), ('Instead of vegtanning, wave hello.', ['wave()']), ('Rather than vegtan the wall, wave hello.', ['wave()']), ('Instead of waving, vegtan the wall.', []), ('Vegtan-free boards are red, wave hello.', ['wave()']), ('Vegtanning the board is slow, wave hello.', ['wave()']), ('Vegtanning seams takes time, wave hello.', ['wave()']), ('Vegtanning the board, grab the red block.', []), ('Veg-tan the wall and wave hello.', [])])
def test_vegtan_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
