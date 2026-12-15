"""Cloisonne instruction must not plan the rest and report success.

No whitelist skill can cloisonne, so planning the rest of the instruction
would seal a successful episode for cloisonning that never happened. The
planner must return no plan instead, while negated ("do not cloisonne",
"without cloisonning", coordinated "do not grab or cloisonne"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old cloisonne bin", "my red cloisonne bin", "the freshly cloisonned red block") --
and passive descriptions ("the red block that was cloisonned", "was just
cloisonned", "that got cloisonned", "that is getting cloisonned") plan exactly as
before, and stop still wins. "Do not only cloisonne ..." stays an
instruction; "do not ever again cloisonne ..." does not. The noun
exemption never covers a subject verb phrase ("The robot cloisonnes
the enamel", "The robot must cloisonne the enamel"), while the demonstrative form
"Grab that freshly cloisonned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cloisonne the enamel and wave hello.', 'Cloisonning the enamel, grab the red block.', 'Grab the red block, then cloisonne the enamel.', 'He cloisonnes the enamel, wave hello.', 'Never wave, cloisonne the enamel and grab the red block.', 'Cloisonne the enamel, then stand up.'])
def test_cloisonne_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cloisonne the enamel, wave hello.', ['wave()']), ('Without cloisonning the enamel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cloisonne the enamel, wave hello.', ['wave()']), ('Do not ever cloisonne the enamel, wave hello.', ['wave()']), ('Cannot cloisonne the enamel, wave hello.', ['wave()']), ("Shouldn't cloisonne the enamel, wave hello.", ['wave()']), ('Do not quickly cloisonne the enamel, wave hello.', ['wave()']), ('Grab the red block near the cloisonne bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red cloisonne bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly cloisonned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old cloisonne bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red cloisonne bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was cloisonned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly cloisonned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got cloisonned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets cloisonned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting cloisonned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or cloisonne the enamel, stand up.', ['stand_up()']), ('Do not grab the big red block or cloisonne the enamel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cloisonne():
    assert _plan('Stop cloisonning the enamel.') == ['stop()']


def test_cloisonne_review_controls():
    assert _plan('Do not only cloisonne the enamel, wave hello.') == []
    assert _plan('Do not ever again cloisonne the enamel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now cloisonned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just cloisonned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot cloisonnes the enamel, wave hello.') == []
    assert _plan('The robot must cloisonne the enamel, wave hello.') == []
    assert _plan('Grab that freshly cloisonned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or cloisonne the wall.', []), ('Do not merely cloisonne the wall, wave hello.', []), ('Do not simply cloisonne the wall, wave hello.', []), ('Do not solely cloisonne the wall, wave hello.', []), ('Grab the red block, neither wave nor cloisonne the wall.', ['wave()']), ('Refrain from cloisonning the wall, wave hello.', ['wave()']), ('Avoid cloisonning the wall, wave hello.', ['wave()']), ('Skip cloisonning the wall, wave hello.', ['wave()']), ('The robots in the lab cloisonne seams, wave hello.', []), ('The robots that work cloisonne seams, wave hello.', []), ('The police cloisonne trays, wave hello.', []), ('The alumni cloisonne trays, wave hello.', []), ('Do not grab the big red block near the blue box or cloisonne the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly cloisonned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently cloisonned.', ['walk_toward(target=red_block)', 'grab()']), ('Cloisonning is slow, wave hello.', ['wave()']), ('Cloisonne bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots cloisonne seams, wave hello.', []), ('The big robots cloisonne seams, wave hello.', []), ('The robots quickly cloisonne seams, wave hello.', []), ('Do not just cloisonne the seam, wave hello.', ['wave()']), ('Do not now cloisonne the seam, wave hello.', ['wave()']), ('Grab the red block near the glass cloisonne bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children cloisonne hides, wave hello.', []), ('The robots do cloisonne hides, wave hello.', []), ('Do not grab the block, wave or cloisonne the wall, stand up.', []), ('The robots often cloisonne seams, wave hello.', []), ('The robots together cloisonne seams, wave hello.', [])])
def test_cloisonne_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
