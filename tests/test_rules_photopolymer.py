"""Photopolymer instruction must not plan the rest and report success.

No whitelist skill can photopolymer, so planning the rest of the instruction
would seal a successful episode for photopolymering that never happened. The
planner must return no plan instead, while negated ("do not photopolymer",
"without photopolymering", coordinated "do not grab or photopolymer"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old photopolymer bin", "my red photopolymer bin", "the freshly photopolymered red block") --
and passive descriptions ("the red block that was photopolymered", "was just
photopolymered", "that got photopolymered", "that is getting photopolymered") plan exactly as
before, and stop still wins. "Do not only photopolymer ..." stays an
instruction; "do not ever again photopolymer ..." does not. The noun
exemption never covers a subject verb phrase ("The robot photopolymers
the plate", "The robot must photopolymer the plate"), while the demonstrative form
"Grab that freshly photopolymered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Photopolymer the plate and wave hello.', 'Photopolymering the plate, grab the red block.', 'Grab the red block, then photopolymer the plate.', 'He photopolymers the plate, wave hello.', 'Never wave, photopolymer the plate and grab the red block.', 'Photopolymer the plate, then stand up.'])
def test_photopolymer_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not photopolymer the plate, wave hello.', ['wave()']), ('Without photopolymering the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never photopolymer the plate, wave hello.', ['wave()']), ('Do not ever photopolymer the plate, wave hello.', ['wave()']), ('Cannot photopolymer the plate, wave hello.', ['wave()']), ("Shouldn't photopolymer the plate, wave hello.", ['wave()']), ('Do not quickly photopolymer the plate, wave hello.', ['wave()']), ('Grab the red block near the photopolymer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red photopolymer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly photopolymered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old photopolymer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red photopolymer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was photopolymered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly photopolymered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got photopolymered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets photopolymered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting photopolymered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or photopolymer the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or photopolymer the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_photopolymer():
    assert _plan('Stop photopolymering the plate.') == ['stop()']


def test_photopolymer_review_controls():
    assert _plan('Do not only photopolymer the plate, wave hello.') == []
    assert _plan('Do not ever again photopolymer the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now photopolymered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just photopolymered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot photopolymers the plate, wave hello.') == []
    assert _plan('The robot must photopolymer the plate, wave hello.') == []
    assert _plan('Grab that freshly photopolymered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or photopolymer the wall.', []), ('Do not merely photopolymer the wall, wave hello.', []), ('Do not simply photopolymer the wall, wave hello.', []), ('Do not solely photopolymer the wall, wave hello.', []), ('Grab the red block, neither wave nor photopolymer the wall.', ['wave()']), ('Refrain from photopolymering the wall, wave hello.', ['wave()']), ('Avoid photopolymering the wall, wave hello.', ['wave()']), ('Skip photopolymering the wall, wave hello.', ['wave()']), ('The robots in the lab photopolymer seams, wave hello.', []), ('The robots that work photopolymer seams, wave hello.', []), ('The police photopolymer trays, wave hello.', []), ('The alumni photopolymer trays, wave hello.', []), ('Do not grab the big red block near the blue box or photopolymer the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly photopolymered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently photopolymered.', ['walk_toward(target=red_block)', 'grab()']), ('Photopolymering is slow, wave hello.', ['wave()']), ('Photopolymer bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots photopolymer seams, wave hello.', []), ('The big robots photopolymer seams, wave hello.', []), ('The robots quickly photopolymer seams, wave hello.', []), ('Do not just photopolymer the seam, wave hello.', ['wave()']), ('Do not now photopolymer the seam, wave hello.', ['wave()']), ('Grab the red block near the glass photopolymer bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children photopolymer hides, wave hello.', []), ('The robots do photopolymer hides, wave hello.', []), ('Do not grab the block, wave or photopolymer the wall, stand up.', []), ('The robots often photopolymer seams, wave hello.', []), ('The robots together photopolymer seams, wave hello.', []), ('Grab the red block near the photopolymers.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining photopolymered, wave hello.', []), ('Do a photopolymer wave.', []), ('Do not grab and photopolymer the wall, wave hello.', ['wave()']), ('Do not under any circumstances photopolymer the wall, wave hello.', ['wave()']), ('Ph otopolymer the wall and wave hello.', []), ('Do not ph otopolymer the wall, wave hello.', ['wave()']), ('Grab the red block and use the photopolymer on it.', []), ('Grab the red block and apply the photopolymer to it.', []), ('Wave hello and pour the photopolymer on the block.', []), ('Grab the red block near the photopolymer on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Photopolymer is slow, wave hello.', ['wave()']), ('Photopolymer coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab photopolymer seams, wave hello.', []), ('The robots that work in the big lab photopolymer seams, wave hello.', []), ('Grab the red block photopolymered yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block photopolymered, wave hello.', []), ('Grab the red block that remains photopolymered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems photopolymered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or photopolymer the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or photopolymer the wall, stand up.', ['stand_up()']), ('No more photopolymering, wave hello.', ['wave()']), ('Instead of photopolymering, wave hello.', ['wave()']), ('Rather than photopolymer the wall, wave hello.', ['wave()']), ('Instead of waving, photopolymer the wall.', []), ('Photopolymer-free boards are red, wave hello.', ['wave()']), ('Photopolymering the board is slow, wave hello.', ['wave()']), ('Photopolymering seams takes time, wave hello.', ['wave()']), ('Photopolymering the board, grab the red block.', []), ('Pho-topolymer the wall and wave hello.', []), ('Do a photopolymer.', []), ('Make a photopolymer.', []), ('Perform a photopolymer.', []), ('Give it a photopolymer.', []), ('Do a photopolymer on the seam, wave hello.', []), ('Do a quick photopolymer, wave hello.', []), ('Do not do a photopolymer, wave hello.', ['wave()']), ('Never give it a photopolymer, wave hello.', ['wave()']), ('Grab the photopolymer bin.', ['walk_toward(target=box)', 'grab()']), ('Make a photopolymer bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot photopolymer pots, wave hello.', []), ('The robot photopolymer cloth, wave hello.', []), ('The big robot photopolymer pots, wave hello.', []), ('It photopolymer pots, wave hello.', []), ('The red photopolymer pots are red, wave hello.', ['wave()']), ('The photopolymer pots are red, wave hello.', ['wave()']), ('The robot photopolymer bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or photopolymer the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or photopolymer the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or photopolymer the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or photopolymer the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, photopolymer the wall.', [])])
def test_photopolymer_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
