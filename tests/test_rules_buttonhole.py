"""Buttonhole instruction must not plan the rest and report success.

No whitelist skill can buttonhole, so planning the rest of the instruction
would seal a successful episode for buttonholing that never happened. The
planner must return no plan instead, while negated ("do not buttonhole",
"without buttonholing", coordinated "do not grab or buttonhole"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old buttonhole bin", "my red buttonhole bin", "the freshly buttonholed red block") --
and passive descriptions ("the red block that was buttonholed", "was just
buttonholed", "that got buttonholed", "that is getting buttonholed") plan exactly as
before, and stop still wins. "Do not only buttonhole ..." stays an
instruction; "do not ever again buttonhole ..." does not. The noun
exemption never covers a subject verb phrase ("The robot buttonholes
the seam", "The robot must buttonhole the seam"), while the demonstrative form
"Grab that freshly buttonholed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Buttonhole the seam and wave hello.', 'Buttonholing the seam, grab the red block.', 'Grab the red block, then buttonhole the seam.', 'He buttonholes the seam, wave hello.', 'Never wave, buttonhole the seam and grab the red block.', 'Buttonhole the seam, then stand up.'])
def test_buttonhole_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not buttonhole the seam, wave hello.', ['wave()']), ('Without buttonholing the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never buttonhole the seam, wave hello.', ['wave()']), ('Do not ever buttonhole the seam, wave hello.', ['wave()']), ('Cannot buttonhole the seam, wave hello.', ['wave()']), ("Shouldn't buttonhole the seam, wave hello.", ['wave()']), ('Do not quickly buttonhole the seam, wave hello.', ['wave()']), ('Grab the red block near the buttonhole bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red buttonhole bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly buttonholed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old buttonhole bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red buttonhole bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was buttonholed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly buttonholed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got buttonholed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets buttonholed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting buttonholed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or buttonhole the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or buttonhole the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_buttonhole():
    assert _plan('Stop buttonholing the seam.') == ['stop()']


def test_buttonhole_review_controls():
    assert _plan('Do not only buttonhole the seam, wave hello.') == []
    assert _plan('Do not ever again buttonhole the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now buttonholed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just buttonholed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot buttonholes the seam, wave hello.') == []
    assert _plan('The robot must buttonhole the seam, wave hello.') == []
    assert _plan('Grab that freshly buttonholed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or buttonhole the wall.', []), ('Do not merely buttonhole the wall, wave hello.', []), ('Do not simply buttonhole the wall, wave hello.', []), ('Do not solely buttonhole the wall, wave hello.', []), ('Do not grab or buttonhole the wall, wave hello.', ['wave()']), ('Do not grab the big red block or buttonhole the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor buttonhole the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from buttonholing the wall, wave hello.', ['wave()']), ('Avoid buttonholing the wall, wave hello.', ['wave()']), ('Skip buttonholing the wall, wave hello.', ['wave()']), ('The robots in the lab buttonhole seams, wave hello.', []), ('The robots that work buttonhole seams, wave hello.', []), ('The police buttonhole trays, wave hello.', []), ('The alumni buttonhole trays, wave hello.', []), ('Do not grab the big red block near the blue box or buttonhole the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly buttonholed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently buttonholed.', ['walk_toward(target=red_block)', 'grab()']), ('Buttonholing is slow, wave hello.', ['wave()']), ('Buttonhole bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the buttonholes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining buttonholed, wave hello.', []), ('Do a buttonhole wave.', []), ('Do not grab and buttonhole the wall, wave hello.', ['wave()']), ('Do not under any circumstances buttonhole the wall, wave hello.', ['wave()']), ('Bu ttonhole the wall and wave hello.', []), ('Do not bu ttonhole the wall, wave hello.', ['wave()']), ('The robots buttonhole seams, wave hello.', []), ('The big robots buttonhole seams, wave hello.', []), ('The robots quickly buttonhole seams, wave hello.', []), ('Do not just buttonhole the seam, wave hello.', ['wave()']), ('Do not now buttonhole the seam, wave hello.', ['wave()']), ('Grab the red block near the glass buttonhole bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children buttonhole hides, wave hello.', []), ('The robots do buttonhole hides, wave hello.', []), ('Do not grab the block, wave or buttonhole the wall, stand up.', []), ('The robots often buttonhole seams, wave hello.', []), ('The robots together buttonhole seams, wave hello.', [])])
def test_buttonhole_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
