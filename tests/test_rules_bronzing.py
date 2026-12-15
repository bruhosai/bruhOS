"""Bronzing instruction must not plan the rest and report success.

No whitelist skill can bronzing, so planning the rest of the instruction
would seal a successful episode for bronzinging that never happened. The
planner must return no plan instead, while negated ("do not bronzing",
"without bronzinging", coordinated "do not grab or bronzing"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bronzing bin", "my red bronzing bin", "the freshly bronzinged red block") --
and passive descriptions ("the red block that was bronzinged", "was just
bronzinged", "that got bronzinged", "that is getting bronzinged") plan exactly as
before, and stop still wins. "Do not only bronzing ..." stays an
instruction; "do not ever again bronzing ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bronzings
the statue", "The robot must bronzing the statue"), while the demonstrative form
"Grab that freshly bronzinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bronzing the statue and wave hello.', 'Bronzinging the statue, grab the red block.', 'Grab the red block, then bronzing the statue.', 'He bronzings the statue, wave hello.', 'Never wave, bronzing the statue and grab the red block.', 'Bronzing the statue, then stand up.'])
def test_bronzing_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bronzing the statue, wave hello.', ['wave()']), ('Without bronzinging the statue, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bronzing the statue, wave hello.', ['wave()']), ('Do not ever bronzing the statue, wave hello.', ['wave()']), ('Cannot bronzing the statue, wave hello.', ['wave()']), ("Shouldn't bronzing the statue, wave hello.", ['wave()']), ('Do not quickly bronzing the statue, wave hello.', ['wave()']), ('Grab the red block near the bronzing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bronzing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bronzinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bronzing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bronzing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bronzinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bronzinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bronzinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bronzinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bronzinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bronzing the statue, stand up.', ['stand_up()']), ('Do not grab the big red block or bronzing the statue, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bronzing():
    assert _plan('Stop bronzinging the statue.') == ['stop()']


def test_bronzing_review_controls():
    assert _plan('Do not only bronzing the statue, wave hello.') == []
    assert _plan('Do not ever again bronzing the statue, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bronzinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bronzinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bronzings the statue, wave hello.') == []
    assert _plan('The robot must bronzing the statue, wave hello.') == []
    assert _plan('Grab that freshly bronzinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bronzing the wall.', []), ('Do not merely bronzing the wall, wave hello.', []), ('Do not simply bronzing the wall, wave hello.', []), ('Do not solely bronzing the wall, wave hello.', []), ('Grab the red block, neither wave nor bronzing the wall.', ['wave()']), ('Refrain from bronzinging the wall, wave hello.', ['wave()']), ('Avoid bronzinging the wall, wave hello.', ['wave()']), ('Skip bronzinging the wall, wave hello.', ['wave()']), ('The robots in the lab bronzing seams, wave hello.', []), ('The robots that work bronzing seams, wave hello.', []), ('The police bronzing trays, wave hello.', []), ('The alumni bronzing trays, wave hello.', []), ('Do not grab the big red block near the blue box or bronzing the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bronzinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bronzinged.', ['walk_toward(target=red_block)', 'grab()']), ('Bronzinging is slow, wave hello.', ['wave()']), ('Bronzing bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots bronzing seams, wave hello.', []), ('The big robots bronzing seams, wave hello.', []), ('The robots quickly bronzing seams, wave hello.', []), ('Do not just bronzing the seam, wave hello.', ['wave()']), ('Do not now bronzing the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bronzing bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bronzing hides, wave hello.', []), ('The robots do bronzing hides, wave hello.', []), ('Do not grab the block, wave or bronzing the wall, stand up.', []), ('The robots often bronzing seams, wave hello.', []), ('The robots together bronzing seams, wave hello.', []), ('Grab the red block near the bronzings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining bronzinged, wave hello.', []), ('Do a bronzing wave.', []), ('Do not grab and bronzing the wall, wave hello.', ['wave()']), ('Do not under any circumstances bronzing the wall, wave hello.', ['wave()']), ('Br onzing the wall and wave hello.', []), ('Do not br onzing the wall, wave hello.', ['wave()']), ('Grab the red block and use the bronzing on it.', []), ('Grab the red block and apply the bronzing to it.', []), ('Wave hello and pour the bronzing on the block.', []), ('Grab the red block near the bronzing on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Bronzing is slow, wave hello.', ['wave()']), ('Bronzing coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab bronzing seams, wave hello.', []), ('The robots that work in the big lab bronzing seams, wave hello.', []), ('Grab the red block bronzinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block bronzinged, wave hello.', []), ('Grab the red block that remains bronzinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems bronzinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or bronzing the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or bronzing the wall, stand up.', ['stand_up()']), ('No more bronzinging, wave hello.', ['wave()']), ('Instead of bronzinging, wave hello.', ['wave()']), ('Rather than bronzing the wall, wave hello.', ['wave()']), ('Instead of waving, bronzing the wall.', []), ('Bronzing-free boards are red, wave hello.', ['wave()']), ('Bronzinging the board is slow, wave hello.', ['wave()']), ('Bronzinging seams takes time, wave hello.', ['wave()']), ('Bronzinging the board, grab the red block.', []), ('Bro-nzing the wall and wave hello.', []), ('Do a bronzing.', []), ('Make a bronzing.', []), ('Perform a bronzing.', []), ('Give it a bronzing.', []), ('Do a bronzing on the seam, wave hello.', []), ('Do a quick bronzing, wave hello.', []), ('Do not do a bronzing, wave hello.', ['wave()']), ('Never give it a bronzing, wave hello.', ['wave()']), ('Grab the bronzing bin.', ['walk_toward(target=box)', 'grab()']), ('Make a bronzing bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot bronzing pots, wave hello.', []), ('The robot bronzing cloth, wave hello.', []), ('The big robot bronzing pots, wave hello.', []), ('It bronzing pots, wave hello.', []), ('The red bronzing pots are red, wave hello.', ['wave()']), ('The bronzing pots are red, wave hello.', ['wave()']), ('The robot bronzing bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or bronzing the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or bronzing the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or bronzing the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or bronzing the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, bronzing the wall.', [])])
def test_bronzing_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
