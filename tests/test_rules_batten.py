"""Batten instruction must not plan the rest and report success.

No whitelist skill can batten, so planning the rest of the instruction
would seal a successful episode for battening that never happened. The
planner must return no plan instead, while negated ("do not batten",
"without battening", coordinated "do not grab or batten"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old batten bin", "my red batten bin", "the freshly battened red block") --
and passive descriptions ("the red block that was battened", "was just
battened", "that got battened", "that is getting battened") plan exactly as
before, and stop still wins. "Do not only batten ..." stays an
instruction; "do not ever again batten ..." does not. The noun
exemption never covers a subject verb phrase ("The robot battens
the weft", "The robot must batten the weft"), while the demonstrative form
"Grab that freshly battened red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Batten the weft and wave hello.', 'Battening the weft, grab the red block.', 'Grab the red block, then batten the weft.', 'He battens the weft, wave hello.', 'Never wave, batten the weft and grab the red block.', 'Batten the weft, then stand up.'])
def test_batten_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not batten the weft, wave hello.', ['wave()']), ('Without battening the weft, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never batten the weft, wave hello.', ['wave()']), ('Do not ever batten the weft, wave hello.', ['wave()']), ('Cannot batten the weft, wave hello.', ['wave()']), ("Shouldn't batten the weft, wave hello.", ['wave()']), ('Do not quickly batten the weft, wave hello.', ['wave()']), ('Grab the red block near the batten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red batten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly battened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old batten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red batten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was battened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly battened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got battened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets battened every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting battened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or batten the weft, stand up.', ['stand_up()']), ('Do not grab the big red block or batten the weft, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_batten():
    assert _plan('Stop battening the weft.') == ['stop()']


def test_batten_review_controls():
    assert _plan('Do not only batten the weft, wave hello.') == []
    assert _plan('Do not ever again batten the weft, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now battened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just battened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot battens the weft, wave hello.') == []
    assert _plan('The robot must batten the weft, wave hello.') == []
    assert _plan('Grab that freshly battened red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or batten the wall.', []), ('Do not merely batten the wall, wave hello.', []), ('Do not simply batten the wall, wave hello.', []), ('Do not solely batten the wall, wave hello.', []), ('Do not grab or batten the wall, wave hello.', ['wave()']), ('Do not grab the big red block or batten the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor batten the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from battening the wall, wave hello.', ['wave()']), ('Avoid battening the wall, wave hello.', ['wave()']), ('Skip battening the wall, wave hello.', ['wave()']), ('The robots in the lab batten seams, wave hello.', []), ('The robots that work batten seams, wave hello.', []), ('The police batten trays, wave hello.', []), ('The alumni batten trays, wave hello.', []), ('Do not grab the big red block near the blue box or batten the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly battened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently battened.', ['walk_toward(target=red_block)', 'grab()']), ('Battening is slow, wave hello.', ['wave()']), ('Batten bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the battens.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining battened, wave hello.', []), ('Do a batten wave.', []), ('Do not grab and batten the wall, wave hello.', ['wave()']), ('Do not under any circumstances batten the wall, wave hello.', ['wave()']), ('Ba tten the wall and wave hello.', []), ('Do not ba tten the wall, wave hello.', ['wave()']), ('Grab the red block and use the batten on it.', []), ('Grab the red block and apply the batten to it.', []), ('Wave hello and pour the batten on the block.', []), ('Grab the red block near the batten on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots batten seams, wave hello.', []), ('The big robots batten seams, wave hello.', []), ('The robots quickly batten seams, wave hello.', []), ('Do not just batten the seam, wave hello.', ['wave()']), ('Do not now batten the seam, wave hello.', ['wave()']), ('Grab the red block near the glass batten bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children batten hides, wave hello.', []), ('The robots do batten hides, wave hello.', []), ('Do not grab the block, wave or batten the wall, stand up.', []), ('The robots often batten seams, wave hello.', []), ('The robots together batten seams, wave hello.', [])])
def test_batten_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
