"""Carbroprint instruction must not plan the rest and report success.

No whitelist skill can carbroprint, so planning the rest of the instruction
would seal a successful episode for carbroprinting that never happened. The
planner must return no plan instead, while negated ("do not carbroprint",
"without carbroprinting", coordinated "do not grab or carbroprint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old carbroprint bin", "my red carbroprint bin", "the freshly carbroprinted red block") --
and passive descriptions ("the red block that was carbroprinted", "was just
carbroprinted", "that got carbroprinted", "that is getting carbroprinted") plan exactly as
before, and stop still wins. "Do not only carbroprint ..." stays an
instruction; "do not ever again carbroprint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot carbroprints
the sheet", "The robot must carbroprint the sheet"), while the demonstrative form
"Grab that freshly carbroprinted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Carbroprint the sheet and wave hello.', 'Carbroprinting the sheet, grab the red block.', 'Grab the red block, then carbroprint the sheet.', 'He carbroprints the sheet, wave hello.', 'Never wave, carbroprint the sheet and grab the red block.', 'Carbroprint the sheet, then stand up.'])
def test_carbroprint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not carbroprint the sheet, wave hello.', ['wave()']), ('Without carbroprinting the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never carbroprint the sheet, wave hello.', ['wave()']), ('Do not ever carbroprint the sheet, wave hello.', ['wave()']), ('Cannot carbroprint the sheet, wave hello.', ['wave()']), ("Shouldn't carbroprint the sheet, wave hello.", ['wave()']), ('Do not quickly carbroprint the sheet, wave hello.', ['wave()']), ('Grab the red block near the carbroprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red carbroprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly carbroprinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old carbroprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red carbroprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was carbroprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly carbroprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got carbroprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets carbroprinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting carbroprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or carbroprint the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or carbroprint the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_carbroprint():
    assert _plan('Stop carbroprinting the sheet.') == ['stop()']


def test_carbroprint_review_controls():
    assert _plan('Do not only carbroprint the sheet, wave hello.') == []
    assert _plan('Do not ever again carbroprint the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now carbroprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just carbroprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot carbroprints the sheet, wave hello.') == []
    assert _plan('The robot must carbroprint the sheet, wave hello.') == []
    assert _plan('Grab that freshly carbroprinted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or carbroprint the wall.', []), ('Do not merely carbroprint the wall, wave hello.', []), ('Do not simply carbroprint the wall, wave hello.', []), ('Do not solely carbroprint the wall, wave hello.', []), ('Grab the red block, neither wave nor carbroprint the wall.', ['wave()']), ('Refrain from carbroprinting the wall, wave hello.', ['wave()']), ('Avoid carbroprinting the wall, wave hello.', ['wave()']), ('Skip carbroprinting the wall, wave hello.', ['wave()']), ('The robots in the lab carbroprint seams, wave hello.', []), ('The robots that work carbroprint seams, wave hello.', []), ('The police carbroprint trays, wave hello.', []), ('The alumni carbroprint trays, wave hello.', []), ('Do not grab the big red block near the blue box or carbroprint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly carbroprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently carbroprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Carbroprinting is slow, wave hello.', ['wave()']), ('Carbroprint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots carbroprint seams, wave hello.', []), ('The big robots carbroprint seams, wave hello.', []), ('The robots quickly carbroprint seams, wave hello.', []), ('Do not just carbroprint the seam, wave hello.', ['wave()']), ('Do not now carbroprint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass carbroprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children carbroprint hides, wave hello.', []), ('The robots do carbroprint hides, wave hello.', []), ('Do not grab the block, wave or carbroprint the wall, stand up.', []), ('The robots often carbroprint seams, wave hello.', []), ('The robots together carbroprint seams, wave hello.', []), ('Grab the red block near the carbroprints.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining carbroprinted, wave hello.', []), ('Do a carbroprint wave.', []), ('Do not grab and carbroprint the wall, wave hello.', ['wave()']), ('Do not under any circumstances carbroprint the wall, wave hello.', ['wave()']), ('Ca rbroprint the wall and wave hello.', []), ('Do not ca rbroprint the wall, wave hello.', ['wave()']), ('Grab the red block and use the carbroprint on it.', []), ('Grab the red block and apply the carbroprint to it.', []), ('Wave hello and pour the carbroprint on the block.', []), ('Grab the red block near the carbroprint on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Carbroprint is slow, wave hello.', ['wave()']), ('Carbroprint coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab carbroprint seams, wave hello.', []), ('The robots that work in the big lab carbroprint seams, wave hello.', []), ('Grab the red block carbroprinted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block carbroprinted, wave hello.', []), ('Grab the red block that remains carbroprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems carbroprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or carbroprint the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or carbroprint the wall, stand up.', ['stand_up()']), ('No more carbroprinting, wave hello.', ['wave()']), ('Instead of carbroprinting, wave hello.', ['wave()']), ('Rather than carbroprint the wall, wave hello.', ['wave()']), ('Instead of waving, carbroprint the wall.', []), ('Carbroprint-free boards are red, wave hello.', ['wave()']), ('Carbroprinting the board is slow, wave hello.', ['wave()']), ('Carbroprinting seams takes time, wave hello.', ['wave()']), ('Carbroprinting the board, grab the red block.', []), ('Car-broprint the wall and wave hello.', []), ('Do a carbroprint.', []), ('Make a carbroprint.', []), ('Perform a carbroprint.', []), ('Give it a carbroprint.', []), ('Do a carbroprint on the seam, wave hello.', []), ('Do a quick carbroprint, wave hello.', []), ('Do not do a carbroprint, wave hello.', ['wave()']), ('Never give it a carbroprint, wave hello.', ['wave()']), ('Grab the carbroprint bin.', ['walk_toward(target=box)', 'grab()']), ('Make a carbroprint bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot carbroprint pots, wave hello.', []), ('The robot carbroprint cloth, wave hello.', []), ('The big robot carbroprint pots, wave hello.', []), ('It carbroprint pots, wave hello.', []), ('The red carbroprint pots are red, wave hello.', ['wave()']), ('The carbroprint pots are red, wave hello.', ['wave()']), ('The robot carbroprint bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or carbroprint the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or carbroprint the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or carbroprint the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or carbroprint the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, carbroprint the wall.', [])])
def test_carbroprint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
