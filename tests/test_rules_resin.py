"""Resin instruction must not plan the rest and report success.

No whitelist skill can resin, so planning the rest of the instruction
would seal a successful episode for resining that never happened. The
planner must return no plan instead, while negated ("do not resin",
"without resining", coordinated "do not grab or resin"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old resin bin", "my red resin bin", "the freshly resined red block") --
and passive descriptions ("the red block that was resined", "was just
resined", "that got resined", "that is getting resined") plan exactly as
before, and stop still wins. "Do not only resin ..." stays an
instruction; "do not ever again resin ..." does not. The noun
exemption never covers a subject verb phrase ("The robot resins
the cloth", "The robot must resin the cloth"), while the demonstrative form
"Grab that freshly resined red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Resin the cloth and wave hello.', 'Resining the cloth, grab the red block.', 'Grab the red block, then resin the cloth.', 'He resins the cloth, wave hello.', 'Never wave, resin the cloth and grab the red block.', 'Resin the cloth, then stand up.'])
def test_resin_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not resin the cloth, wave hello.', ['wave()']), ('Without resining the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never resin the cloth, wave hello.', ['wave()']), ('Do not ever resin the cloth, wave hello.', ['wave()']), ('Cannot resin the cloth, wave hello.', ['wave()']), ("Shouldn't resin the cloth, wave hello.", ['wave()']), ('Do not quickly resin the cloth, wave hello.', ['wave()']), ('Grab the red block near the resin bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red resin bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly resined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old resin bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red resin bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was resined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly resined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got resined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets resined every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting resined.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or resin the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or resin the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_resin():
    assert _plan('Stop resining the cloth.') == ['stop()']


def test_resin_review_controls():
    assert _plan('Do not only resin the cloth, wave hello.') == []
    assert _plan('Do not ever again resin the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now resined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just resined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot resins the cloth, wave hello.') == []
    assert _plan('The robot must resin the cloth, wave hello.') == []
    assert _plan('Grab that freshly resined red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or resin the wall.', []), ('Do not merely resin the wall, wave hello.', []), ('Do not simply resin the wall, wave hello.', []), ('Do not solely resin the wall, wave hello.', []), ('Do not grab or resin the wall, wave hello.', ['wave()']), ('Do not grab the big red block or resin the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor resin the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from resining the wall, wave hello.', ['wave()']), ('Avoid resining the wall, wave hello.', ['wave()']), ('Skip resining the wall, wave hello.', ['wave()']), ('The robots in the lab resin seams, wave hello.', []), ('The robots that work resin seams, wave hello.', []), ('The police resin trays, wave hello.', []), ('The alumni resin trays, wave hello.', []), ('Do not grab the big red block near the blue box or resin the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly resined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently resined.', ['walk_toward(target=red_block)', 'grab()']), ('Resining is slow, wave hello.', ['wave()']), ('Resin bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the resins.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining resined, wave hello.', []), ('Do a resin wave.', []), ('Do not grab and resin the wall, wave hello.', ['wave()']), ('Do not under any circumstances resin the wall, wave hello.', ['wave()']), ('Re sin the wall and wave hello.', []), ('Do not re sin the wall, wave hello.', ['wave()']), ('The robots resin seams, wave hello.', []), ('The big robots resin seams, wave hello.', []), ('The robots quickly resin seams, wave hello.', []), ('Do not just resin the seam, wave hello.', ['wave()']), ('Do not now resin the seam, wave hello.', ['wave()']), ('Grab the red block near the glass resin bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children resin hides, wave hello.', []), ('The robots do resin hides, wave hello.', []), ('Do not grab the block, wave or resin the wall, stand up.', []), ('The robots often resin seams, wave hello.', []), ('The robots together resin seams, wave hello.', [])])
def test_resin_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
