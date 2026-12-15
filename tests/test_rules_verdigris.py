"""Verdigris instruction must not plan the rest and report success.

No whitelist skill can verdigris, so planning the rest of the instruction
would seal a successful episode for verdigrising that never happened. The
planner must return no plan instead, while negated ("do not verdigris",
"without verdigrising", coordinated "do not grab or verdigris"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old verdigris bin", "my red verdigris bin", "the freshly verdigrised red block") --
and passive descriptions ("the red block that was verdigrised", "was just
verdigrised", "that got verdigrised", "that is getting verdigrised") plan exactly as
before, and stop still wins. "Do not only verdigris ..." stays an
instruction; "do not ever again verdigris ..." does not. The noun
exemption never covers a subject verb phrase ("The robot verdigriss
the statue", "The robot must verdigris the statue"), while the demonstrative form
"Grab that freshly verdigrised red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Verdigris the statue and wave hello.', 'Verdigrising the statue, grab the red block.', 'Grab the red block, then verdigris the statue.', 'He verdigriss the statue, wave hello.', 'Never wave, verdigris the statue and grab the red block.', 'Verdigris the statue, then stand up.'])
def test_verdigris_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not verdigris the statue, wave hello.', ['wave()']), ('Without verdigrising the statue, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never verdigris the statue, wave hello.', ['wave()']), ('Do not ever verdigris the statue, wave hello.', ['wave()']), ('Cannot verdigris the statue, wave hello.', ['wave()']), ("Shouldn't verdigris the statue, wave hello.", ['wave()']), ('Do not quickly verdigris the statue, wave hello.', ['wave()']), ('Grab the red block near the verdigris bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red verdigris bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly verdigrised red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old verdigris bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red verdigris bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was verdigrised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly verdigrised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got verdigrised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets verdigrised every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting verdigrised.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or verdigris the statue, stand up.', ['stand_up()']), ('Do not grab the big red block or verdigris the statue, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_verdigris():
    assert _plan('Stop verdigrising the statue.') == ['stop()']


def test_verdigris_review_controls():
    assert _plan('Do not only verdigris the statue, wave hello.') == []
    assert _plan('Do not ever again verdigris the statue, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now verdigrised.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just verdigrised.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot verdigriss the statue, wave hello.') == []
    assert _plan('The robot must verdigris the statue, wave hello.') == []
    assert _plan('Grab that freshly verdigrised red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or verdigris the wall.', []), ('Do not merely verdigris the wall, wave hello.', []), ('Do not simply verdigris the wall, wave hello.', []), ('Do not solely verdigris the wall, wave hello.', []), ('Grab the red block, neither wave nor verdigris the wall.', ['wave()']), ('Refrain from verdigrising the wall, wave hello.', ['wave()']), ('Avoid verdigrising the wall, wave hello.', ['wave()']), ('Skip verdigrising the wall, wave hello.', ['wave()']), ('The robots in the lab verdigris seams, wave hello.', []), ('The robots that work verdigris seams, wave hello.', []), ('The police verdigris trays, wave hello.', []), ('The alumni verdigris trays, wave hello.', []), ('Do not grab the big red block near the blue box or verdigris the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly verdigrised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently verdigrised.', ['walk_toward(target=red_block)', 'grab()']), ('Verdigrising is slow, wave hello.', ['wave()']), ('Verdigris bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots verdigris seams, wave hello.', []), ('The big robots verdigris seams, wave hello.', []), ('The robots quickly verdigris seams, wave hello.', []), ('Do not just verdigris the seam, wave hello.', ['wave()']), ('Do not now verdigris the seam, wave hello.', ['wave()']), ('Grab the red block near the glass verdigris bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children verdigris hides, wave hello.', []), ('The robots do verdigris hides, wave hello.', []), ('Do not grab the block, wave or verdigris the wall, stand up.', []), ('The robots often verdigris seams, wave hello.', []), ('The robots together verdigris seams, wave hello.', []), ('Grab the red block near the verdigriss.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining verdigrised, wave hello.', []), ('Do a verdigris wave.', []), ('Do not grab and verdigris the wall, wave hello.', ['wave()']), ('Do not under any circumstances verdigris the wall, wave hello.', ['wave()']), ('Ve rdigris the wall and wave hello.', []), ('Do not ve rdigris the wall, wave hello.', ['wave()']), ('Grab the red block and use the verdigris on it.', []), ('Grab the red block and apply the verdigris to it.', []), ('Wave hello and pour the verdigris on the block.', []), ('Grab the red block near the verdigris on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Verdigris is slow, wave hello.', ['wave()']), ('Verdigris coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab verdigris seams, wave hello.', []), ('The robots that work in the big lab verdigris seams, wave hello.', []), ('Grab the red block verdigrised yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block verdigrised, wave hello.', []), ('Grab the red block that remains verdigrised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems verdigrised.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or verdigris the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or verdigris the wall, stand up.', ['stand_up()']), ('No more verdigrising, wave hello.', ['wave()']), ('Instead of verdigrising, wave hello.', ['wave()']), ('Rather than verdigris the wall, wave hello.', ['wave()']), ('Instead of waving, verdigris the wall.', []), ('Verdigris-free boards are red, wave hello.', ['wave()']), ('Verdigrising the board is slow, wave hello.', ['wave()']), ('Verdigrising seams takes time, wave hello.', ['wave()']), ('Verdigrising the board, grab the red block.', []), ('Ver-digris the wall and wave hello.', []), ('Do a verdigris.', []), ('Make a verdigris.', []), ('Perform a verdigris.', []), ('Give it a verdigris.', []), ('Do a verdigris on the seam, wave hello.', []), ('Do a quick verdigris, wave hello.', []), ('Do not do a verdigris, wave hello.', ['wave()']), ('Never give it a verdigris, wave hello.', ['wave()']), ('Grab the verdigris bin.', ['walk_toward(target=box)', 'grab()']), ('Make a verdigris bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot verdigris pots, wave hello.', []), ('The robot verdigris cloth, wave hello.', []), ('The big robot verdigris pots, wave hello.', []), ('It verdigris pots, wave hello.', []), ('The red verdigris pots are red, wave hello.', ['wave()']), ('The verdigris pots are red, wave hello.', ['wave()']), ('The robot verdigris bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or verdigris the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or verdigris the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or verdigris the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or verdigris the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, verdigris the wall.', [])])
def test_verdigris_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
