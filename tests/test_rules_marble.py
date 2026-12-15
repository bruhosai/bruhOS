"""Marble instruction must not plan the rest and report success.

No whitelist skill can marble, so planning the rest of the instruction
would seal a successful episode for marbling that never happened. The
planner must return no plan instead, while negated ("do not marble",
"without marbling", coordinated "do not grab or marble"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old marble bin", "my red marble bin", "the freshly marbled red block") --
and passive descriptions ("the red block that was marbled", "was just
marbled", "that got marbled", "that is getting marbled") plan exactly as
before, and stop still wins. "Do not only marble ..." stays an
instruction; "do not ever again marble ..." does not. The noun
exemption never covers a subject verb phrase ("The robot marbles
the sheet", "The robot must marble the sheet"), while the demonstrative form
"Grab that freshly marbled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Marble the sheet and wave hello.', 'Marbling the sheet, grab the red block.', 'Grab the red block, then marble the sheet.', 'He marbles the sheet, wave hello.', 'Never wave, marble the sheet and grab the red block.', 'Marble the sheet, then stand up.'])
def test_marble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not marble the sheet, wave hello.', ['wave()']), ('Without marbling the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never marble the sheet, wave hello.', ['wave()']), ('Do not ever marble the sheet, wave hello.', ['wave()']), ('Cannot marble the sheet, wave hello.', ['wave()']), ("Shouldn't marble the sheet, wave hello.", ['wave()']), ('Do not quickly marble the sheet, wave hello.', ['wave()']), ('Grab the red block near the marble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red marble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly marbled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old marble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red marble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was marbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly marbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got marbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets marbled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting marbled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or marble the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or marble the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_marble():
    assert _plan('Stop marbling the sheet.') == ['stop()']


def test_marble_review_controls():
    assert _plan('Do not only marble the sheet, wave hello.') == []
    assert _plan('Do not ever again marble the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now marbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just marbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot marbles the sheet, wave hello.') == []
    assert _plan('The robot must marble the sheet, wave hello.') == []
    assert _plan('Grab that freshly marbled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or marble the wall.', []), ('Do not merely marble the wall, wave hello.', []), ('Do not simply marble the wall, wave hello.', []), ('Do not solely marble the wall, wave hello.', []), ('Do not grab or marble the wall, wave hello.', ['wave()']), ('Do not grab the big red block or marble the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor marble the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from marbling the wall, wave hello.', ['wave()']), ('Avoid marbling the wall, wave hello.', ['wave()']), ('Skip marbling the wall, wave hello.', ['wave()']), ('The robots in the lab marble seams, wave hello.', []), ('The robots that work marble seams, wave hello.', []), ('The police marble trays, wave hello.', []), ('The alumni marble trays, wave hello.', []), ('Do not grab the big red block near the blue box or marble the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly marbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently marbled.', ['walk_toward(target=red_block)', 'grab()']), ('Marbling is slow, wave hello.', ['wave()']), ('Marble bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the marbles.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining marbled, wave hello.', []), ('Do a marble wave.', []), ('Do not grab and marble the wall, wave hello.', ['wave()']), ('Do not under any circumstances marble the wall, wave hello.', ['wave()']), ('Ma rble the wall and wave hello.', []), ('Do not ma rble the wall, wave hello.', ['wave()']), ('Grab the red block and use the marble on it.', []), ('Grab the red block and apply the marble to it.', []), ('Wave hello and pour the marble on the block.', []), ('Grab the red block near the marble on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots marble seams, wave hello.', []), ('The big robots marble seams, wave hello.', []), ('The robots quickly marble seams, wave hello.', []), ('Do not just marble the seam, wave hello.', ['wave()']), ('Do not now marble the seam, wave hello.', ['wave()']), ('Grab the red block near the glass marble bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children marble hides, wave hello.', []), ('The robots do marble hides, wave hello.', []), ('Do not grab the block, wave or marble the wall, stand up.', []), ('The robots often marble seams, wave hello.', []), ('The robots together marble seams, wave hello.', [])])
def test_marble_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
