"""Japan instruction must not plan the rest and report success.

No whitelist skill can japan, so planning the rest of the instruction
would seal a successful episode for japanning that never happened. The
planner must return no plan instead, while negated ("do not japan",
"without japanning", coordinated "do not grab or japan"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old japan bin", "my red japan bin", "the freshly japanned red block") --
and passive descriptions ("the red block that was japanned", "was just
japanned", "that got japanned", "that is getting japanned") plan exactly as
before, and stop still wins. "Do not only japan ..." stays an
instruction; "do not ever again japan ..." does not. The noun
exemption never covers a subject verb phrase ("The robot japans
the tray", "The robot must japan the tray"), while the demonstrative form
"Grab that freshly japanned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Japan the tray and wave hello.', 'Japanning the tray, grab the red block.', 'Grab the red block, then japan the tray.', 'He japans the tray, wave hello.', 'Never wave, japan the tray and grab the red block.', 'Japan the tray, then stand up.'])
def test_japan_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not japan the tray, wave hello.', ['wave()']), ('Without japanning the tray, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never japan the tray, wave hello.', ['wave()']), ('Do not ever japan the tray, wave hello.', ['wave()']), ('Cannot japan the tray, wave hello.', ['wave()']), ("Shouldn't japan the tray, wave hello.", ['wave()']), ('Do not quickly japan the tray, wave hello.', ['wave()']), ('Grab the red block near the japan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red japan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly japanned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old japan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red japan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was japanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly japanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got japanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets japanned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting japanned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or japan the tray, stand up.', ['stand_up()']), ('Do not grab the big red block or japan the tray, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_japan():
    assert _plan('Stop japanning the tray.') == ['stop()']


def test_japan_review_controls():
    assert _plan('Do not only japan the tray, wave hello.') == []
    assert _plan('Do not ever again japan the tray, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now japanned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just japanned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot japans the tray, wave hello.') == []
    assert _plan('The robot must japan the tray, wave hello.') == []
    assert _plan('Grab that freshly japanned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or japan the wall.', []), ('Do not merely japan the wall, wave hello.', []), ('Do not simply japan the wall, wave hello.', []), ('Do not solely japan the wall, wave hello.', []), ('Do not grab or japan the wall, wave hello.', ['wave()']), ('Do not grab the big red block or japan the wall, wave hello.', ['wave()']), ('The robots japan seams, wave hello.', []), ('The big robots japan seams, wave hello.', []), ('The robots quickly japan seams, wave hello.', []), ('Do not just japan the seam, wave hello.', ['wave()']), ('Do not now japan the seam, wave hello.', ['wave()']), ('Grab the red block near the glass japan bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children japan hides, wave hello.', []), ('The robots do japan hides, wave hello.', []), ('Do not grab the block, wave or japan the wall, stand up.', [])])
def test_japan_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or japan the wall.', []), ('Do not merely japan the wall, wave hello.', []), ('Do not simply japan the wall, wave hello.', []), ('Do not solely japan the wall, wave hello.', []), ('Do not grab or japan the wall, wave hello.', ['wave()']), ('Do not grab the big red block or japan the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor japan the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from japanning the wall, wave hello.', ['wave()']), ('Avoid japanning the wall, wave hello.', ['wave()']), ('Skip japanning the wall, wave hello.', ['wave()']), ('The robots japan seams, wave hello.', []), ('The big robots japan seams, wave hello.', []), ('The robots quickly japan seams, wave hello.', []), ('Do not just japan the seam, wave hello.', ['wave()']), ('Do not now japan the seam, wave hello.', ['wave()']), ('Grab the red block near the glass japan bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children japan hides, wave hello.', []), ('The robots do japan hides, wave hello.', []), ('Do not grab the block, wave or japan the wall, stand up.', []), ('The robots often japan seams, wave hello.', []), ('The robots together japan seams, wave hello.', [])])
def test_japan_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or japan the wall.', []), ('Do not merely japan the wall, wave hello.', []), ('Do not simply japan the wall, wave hello.', []), ('Do not solely japan the wall, wave hello.', []), ('Do not grab or japan the wall, wave hello.', ['wave()']), ('Do not grab the big red block or japan the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor japan the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from japanning the wall, wave hello.', ['wave()']), ('Avoid japanning the wall, wave hello.', ['wave()']), ('Skip japanning the wall, wave hello.', ['wave()']), ('The robots in the lab japan seams, wave hello.', []), ('The robots that work japan seams, wave hello.', []), ('The police japan trays, wave hello.', []), ('The alumni japan trays, wave hello.', []), ('Do not grab the big red block near the blue box or japan the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly japanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently japanned.', ['walk_toward(target=red_block)', 'grab()']), ('Japanning is slow, wave hello.', ['wave()']), ('Japan bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the japans.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining japanned, wave hello.', []), ('Do a japan wave.', []), ('Do not grab and japan the wall, wave hello.', ['wave()']), ('Do not under any circumstances japan the wall, wave hello.', ['wave()']), ('Ja pan the wall and wave hello.', []), ('Do not ja pan the wall, wave hello.', ['wave()']), ('Grab the red block and use the japan on it.', []), ('Grab the red block and apply the japan to it.', []), ('Wave hello and pour the japan on the block.', []), ('Grab the red block near the japan on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Japan is slow, wave hello.', ['wave()']), ('Japan coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab japan seams, wave hello.', []), ('The robots that work in the big lab japan seams, wave hello.', []), ('Grab the red block japanned yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block japanned, wave hello.', []), ('Grab the red block that remains japanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems japanned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or japan the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or japan the wall, stand up.', ['stand_up()']), ('No more japanning, wave hello.', ['wave()']), ('Instead of japanning, wave hello.', ['wave()']), ('Rather than japan the wall, wave hello.', ['wave()']), ('Instead of waving, japan the wall.', []), ('Japan-free boards are red, wave hello.', ['wave()']), ('Japanning the board is slow, wave hello.', ['wave()']), ('Japanning seams takes time, wave hello.', ['wave()']), ('Japanning the board, grab the red block.', []), ('Jap-an the wall and wave hello.', []), ('Grab the red block japanned yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block japanned, wave hello.', []), ('The robots japan seams, wave hello.', []), ('The big robots japan seams, wave hello.', []), ('The robots quickly japan seams, wave hello.', []), ('Do not just japan the seam, wave hello.', ['wave()']), ('Do not now japan the seam, wave hello.', ['wave()']), ('Grab the red block near the glass japan bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children japan hides, wave hello.', []), ('The robots do japan hides, wave hello.', []), ('Do not grab the block, wave or japan the wall, stand up.', []), ('The robots often japan seams, wave hello.', []), ('The robots together japan seams, wave hello.', [])])
def test_japan_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
