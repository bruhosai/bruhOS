"""Sandcarve instruction must not plan the rest and report success.

No whitelist skill can sandcarve, so planning the rest of the instruction
would seal a successful episode for sandcarving that never happened. The
planner must return no plan instead, while negated ("do not sandcarve",
"without sandcarving", coordinated "do not grab or sandcarve"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sandcarve bin", "my red sandcarve bin", "the freshly sandcarved red block") --
and passive descriptions ("the red block that was sandcarved", "was just
sandcarved", "that got sandcarved", "that is getting sandcarved") plan exactly as
before, and stop still wins. "Do not only sandcarve ..." stays an
instruction; "do not ever again sandcarve ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sandcarves
the glass", "The robot must sandcarve the glass"), while the demonstrative form
"Grab that freshly sandcarved red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sandcarve the glass and wave hello.', 'Sandcarving the glass, grab the red block.', 'Grab the red block, then sandcarve the glass.', 'He sandcarves the glass, wave hello.', 'Never wave, sandcarve the glass and grab the red block.', 'Sandcarve the glass, then stand up.'])
def test_sandcarve_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sandcarve the glass, wave hello.', ['wave()']), ('Without sandcarving the glass, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sandcarve the glass, wave hello.', ['wave()']), ('Do not ever sandcarve the glass, wave hello.', ['wave()']), ('Cannot sandcarve the glass, wave hello.', ['wave()']), ("Shouldn't sandcarve the glass, wave hello.", ['wave()']), ('Do not quickly sandcarve the glass, wave hello.', ['wave()']), ('Grab the red block near the sandcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sandcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sandcarved red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sandcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sandcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sandcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sandcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sandcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sandcarved every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sandcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sandcarve the glass, stand up.', ['stand_up()']), ('Do not grab the big red block or sandcarve the glass, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sandcarve():
    assert _plan('Stop sandcarving the glass.') == ['stop()']


def test_sandcarve_review_controls():
    assert _plan('Do not only sandcarve the glass, wave hello.') == []
    assert _plan('Do not ever again sandcarve the glass, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sandcarved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sandcarved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sandcarves the glass, wave hello.') == []
    assert _plan('The robot must sandcarve the glass, wave hello.') == []
    assert _plan('Grab that freshly sandcarved red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sandcarve the wall.', []), ('Do not merely sandcarve the wall, wave hello.', []), ('Do not simply sandcarve the wall, wave hello.', []), ('Do not solely sandcarve the wall, wave hello.', []), ('Grab the red block, neither wave nor sandcarve the wall.', ['wave()']), ('Refrain from sandcarving the wall, wave hello.', ['wave()']), ('Avoid sandcarving the wall, wave hello.', ['wave()']), ('Skip sandcarving the wall, wave hello.', ['wave()']), ('The robots in the lab sandcarve seams, wave hello.', []), ('The robots that work sandcarve seams, wave hello.', []), ('The police sandcarve trays, wave hello.', []), ('The alumni sandcarve trays, wave hello.', []), ('Do not grab the big red block near the blue box or sandcarve the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sandcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently sandcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Sandcarving is slow, wave hello.', ['wave()']), ('Sandcarve bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots sandcarve seams, wave hello.', []), ('The big robots sandcarve seams, wave hello.', []), ('The robots quickly sandcarve seams, wave hello.', []), ('Do not just sandcarve the seam, wave hello.', ['wave()']), ('Do not now sandcarve the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sandcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sandcarve hides, wave hello.', []), ('The robots do sandcarve hides, wave hello.', []), ('Do not grab the block, wave or sandcarve the wall, stand up.', []), ('The robots often sandcarve seams, wave hello.', []), ('The robots together sandcarve seams, wave hello.', []), ('Grab the red block near the sandcarves.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining sandcarved, wave hello.', []), ('Do a sandcarve wave.', []), ('Do not grab and sandcarve the wall, wave hello.', ['wave()']), ('Do not under any circumstances sandcarve the wall, wave hello.', ['wave()']), ('Sa ndcarve the wall and wave hello.', []), ('Do not sa ndcarve the wall, wave hello.', ['wave()']), ('Grab the red block and use the sandcarve on it.', []), ('Grab the red block and apply the sandcarve to it.', []), ('Wave hello and pour the sandcarve on the block.', []), ('Grab the red block near the sandcarve on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Sandcarve is slow, wave hello.', ['wave()']), ('Sandcarve coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab sandcarve seams, wave hello.', []), ('The robots that work in the big lab sandcarve seams, wave hello.', []), ('Grab the red block sandcarved yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block sandcarved, wave hello.', []), ('Grab the red block that remains sandcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems sandcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or sandcarve the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or sandcarve the wall, stand up.', ['stand_up()']), ('No more sandcarving, wave hello.', ['wave()']), ('Instead of sandcarving, wave hello.', ['wave()']), ('Rather than sandcarve the wall, wave hello.', ['wave()']), ('Instead of waving, sandcarve the wall.', []), ('Sandcarve-free boards are red, wave hello.', ['wave()']), ('Sandcarving the board is slow, wave hello.', ['wave()']), ('Sandcarving seams takes time, wave hello.', ['wave()']), ('Sandcarving the board, grab the red block.', []), ('San-dcarve the wall and wave hello.', [])])
def test_sandcarve_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
