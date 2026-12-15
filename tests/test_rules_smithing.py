"""Smithing instruction must not plan the rest and report success.

No whitelist skill can smithing, so planning the rest of the instruction
would seal a successful episode for smithinging that never happened. The
planner must return no plan instead, while negated ("do not smithing",
"without smithinging", coordinated "do not grab or smithing"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old smithing bin", "my red smithing bin", "the freshly smithinged red block") --
and passive descriptions ("the red block that was smithinged", "was just
smithinged", "that got smithinged", "that is getting smithinged") plan exactly as
before, and stop still wins. "Do not only smithing ..." stays an
instruction; "do not ever again smithing ..." does not. The noun
exemption never covers a subject verb phrase ("The robot smithings
the blade", "The robot must smithing the blade"), while the demonstrative form
"Grab that freshly smithinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Smithing the blade and wave hello.', 'Smithinging the blade, grab the red block.', 'Grab the red block, then smithing the blade.', 'He smithings the blade, wave hello.', 'Never wave, smithing the blade and grab the red block.', 'Smithing the blade, then stand up.'])
def test_smithing_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not smithing the blade, wave hello.', ['wave()']), ('Without smithinging the blade, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never smithing the blade, wave hello.', ['wave()']), ('Do not ever smithing the blade, wave hello.', ['wave()']), ('Cannot smithing the blade, wave hello.', ['wave()']), ("Shouldn't smithing the blade, wave hello.", ['wave()']), ('Do not quickly smithing the blade, wave hello.', ['wave()']), ('Grab the red block near the smithing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red smithing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly smithinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old smithing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red smithing bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was smithinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly smithinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got smithinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets smithinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting smithinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or smithing the blade, stand up.', ['stand_up()']), ('Do not grab the big red block or smithing the blade, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_smithing():
    assert _plan('Stop smithinging the blade.') == ['stop()']


def test_smithing_review_controls():
    assert _plan('Do not only smithing the blade, wave hello.') == []
    assert _plan('Do not ever again smithing the blade, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now smithinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just smithinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot smithings the blade, wave hello.') == []
    assert _plan('The robot must smithing the blade, wave hello.') == []
    assert _plan('Grab that freshly smithinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or smithing the wall.', []), ('Do not merely smithing the wall, wave hello.', []), ('Do not simply smithing the wall, wave hello.', []), ('Do not solely smithing the wall, wave hello.', []), ('Grab the red block, neither wave nor smithing the wall.', ['wave()']), ('Refrain from smithinging the wall, wave hello.', ['wave()']), ('Avoid smithinging the wall, wave hello.', ['wave()']), ('Skip smithinging the wall, wave hello.', ['wave()']), ('The robots in the lab smithing seams, wave hello.', []), ('The robots that work smithing seams, wave hello.', []), ('The police smithing trays, wave hello.', []), ('The alumni smithing trays, wave hello.', []), ('Do not grab the big red block near the blue box or smithing the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly smithinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently smithinged.', ['walk_toward(target=red_block)', 'grab()']), ('Smithinging is slow, wave hello.', ['wave()']), ('Smithing bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots smithing seams, wave hello.', []), ('The big robots smithing seams, wave hello.', []), ('The robots quickly smithing seams, wave hello.', []), ('Do not just smithing the seam, wave hello.', ['wave()']), ('Do not now smithing the seam, wave hello.', ['wave()']), ('Grab the red block near the glass smithing bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children smithing hides, wave hello.', []), ('The robots do smithing hides, wave hello.', []), ('Do not grab the block, wave or smithing the wall, stand up.', []), ('The robots often smithing seams, wave hello.', []), ('The robots together smithing seams, wave hello.', []), ('Grab the red block near the smithings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining smithinged, wave hello.', []), ('Do a smithing wave.', []), ('Do not grab and smithing the wall, wave hello.', ['wave()']), ('Do not under any circumstances smithing the wall, wave hello.', ['wave()']), ('Sm ithing the wall and wave hello.', []), ('Do not sm ithing the wall, wave hello.', ['wave()']), ('Grab the red block and use the smithing on it.', []), ('Grab the red block and apply the smithing to it.', []), ('Wave hello and pour the smithing on the block.', []), ('Grab the red block near the smithing on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Smithing is slow, wave hello.', ['wave()']), ('Smithing coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab smithing seams, wave hello.', []), ('The robots that work in the big lab smithing seams, wave hello.', []), ('Grab the red block smithinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block smithinged, wave hello.', []), ('Grab the red block that remains smithinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems smithinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or smithing the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or smithing the wall, stand up.', ['stand_up()']), ('No more smithinging, wave hello.', ['wave()']), ('Instead of smithinging, wave hello.', ['wave()']), ('Rather than smithing the wall, wave hello.', ['wave()']), ('Instead of waving, smithing the wall.', []), ('Smithing-free boards are red, wave hello.', ['wave()']), ('Smithinging the board is slow, wave hello.', ['wave()']), ('Smithinging seams takes time, wave hello.', ['wave()']), ('Smithinging the board, grab the red block.', []), ('Smi-thing the wall and wave hello.', []), ('Do a smithing.', []), ('Make a smithing.', []), ('Perform a smithing.', []), ('Give it a smithing.', []), ('Do a smithing on the seam, wave hello.', []), ('Do a quick smithing, wave hello.', []), ('Do not do a smithing, wave hello.', ['wave()']), ('Never give it a smithing, wave hello.', ['wave()']), ('Grab the smithing bin.', ['walk_toward(target=box)', 'grab()']), ('Make a smithing bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot smithing pots, wave hello.', []), ('The robot smithing cloth, wave hello.', []), ('The big robot smithing pots, wave hello.', []), ('It smithing pots, wave hello.', []), ('The red smithing pots are red, wave hello.', ['wave()']), ('The smithing pots are red, wave hello.', ['wave()']), ('The robot smithing bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or smithing the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or smithing the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or smithing the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or smithing the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, smithing the wall.', [])])
def test_smithing_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
