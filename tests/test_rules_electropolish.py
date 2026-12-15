"""Electropolish instruction must not plan the rest and report success.

No whitelist skill can electropolish, so planning the rest of the instruction
would seal a successful episode for electropolishing that never happened. The
planner must return no plan instead, while negated ("do not electropolish",
"without electropolishing", coordinated "do not grab or electropolish"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old electropolish bin", "my red electropolish bin", "the freshly electropolished red block") --
and passive descriptions ("the red block that was electropolished", "was just
electropolished", "that got electropolished", "that is getting electropolished") plan exactly as
before, and stop still wins. "Do not only electropolish ..." stays an
instruction; "do not ever again electropolish ..." does not. The noun
exemption never covers a subject verb phrase ("The robot electropolishes
the steel", "The robot must electropolish the steel"), while the demonstrative form
"Grab that freshly electropolished red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Electropolish the steel and wave hello.', 'Electropolishing the steel, grab the red block.', 'Grab the red block, then electropolish the steel.', 'He electropolishes the steel, wave hello.', 'Never wave, electropolish the steel and grab the red block.', 'Electropolish the steel, then stand up.'])
def test_electropolish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not electropolish the steel, wave hello.', ['wave()']), ('Without electropolishing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never electropolish the steel, wave hello.', ['wave()']), ('Do not ever electropolish the steel, wave hello.', ['wave()']), ('Cannot electropolish the steel, wave hello.', ['wave()']), ("Shouldn't electropolish the steel, wave hello.", ['wave()']), ('Do not quickly electropolish the steel, wave hello.', ['wave()']), ('Grab the red block near the electropolish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red electropolish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly electropolished red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old electropolish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red electropolish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was electropolished.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly electropolished.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got electropolished.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets electropolished every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting electropolished.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or electropolish the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or electropolish the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_electropolish():
    assert _plan('Stop electropolishing the steel.') == ['stop()']


def test_electropolish_review_controls():
    assert _plan('Do not only electropolish the steel, wave hello.') == []
    assert _plan('Do not ever again electropolish the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now electropolished.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just electropolished.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot electropolishes the steel, wave hello.') == []
    assert _plan('The robot must electropolish the steel, wave hello.') == []
    assert _plan('Grab that freshly electropolished red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or electropolish the wall.', []), ('Do not merely electropolish the wall, wave hello.', []), ('Do not simply electropolish the wall, wave hello.', []), ('Do not solely electropolish the wall, wave hello.', []), ('Do not grab or electropolish the wall, wave hello.', ['wave()']), ('Do not grab the big red block or electropolish the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor electropolish the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from electropolishing the wall, wave hello.', ['wave()']), ('Avoid electropolishing the wall, wave hello.', ['wave()']), ('Skip electropolishing the wall, wave hello.', ['wave()']), ('The robots in the lab electropolish seams, wave hello.', []), ('The robots that work electropolish seams, wave hello.', []), ('The police electropolish trays, wave hello.', []), ('The alumni electropolish trays, wave hello.', []), ('Do not grab the big red block near the blue box or electropolish the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly electropolished.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently electropolished.', ['walk_toward(target=red_block)', 'grab()']), ('Electropolishing is slow, wave hello.', ['wave()']), ('Electropolish bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the electropolishes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining electropolished, wave hello.', []), ('Do a electropolish wave.', []), ('Do not grab and electropolish the wall, wave hello.', ['wave()']), ('Do not under any circumstances electropolish the wall, wave hello.', ['wave()']), ('El ectropolish the wall and wave hello.', []), ('Do not el ectropolish the wall, wave hello.', ['wave()']), ('Grab the red block and use the electropolish on it.', []), ('Grab the red block and apply the electropolish to it.', []), ('Wave hello and pour the electropolish on the block.', []), ('Grab the red block near the electropolish on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots electropolish seams, wave hello.', []), ('The big robots electropolish seams, wave hello.', []), ('The robots quickly electropolish seams, wave hello.', []), ('Do not just electropolish the seam, wave hello.', ['wave()']), ('Do not now electropolish the seam, wave hello.', ['wave()']), ('Grab the red block near the glass electropolish bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children electropolish hides, wave hello.', []), ('The robots do electropolish hides, wave hello.', []), ('Do not grab the block, wave or electropolish the wall, stand up.', []), ('The robots often electropolish seams, wave hello.', []), ('The robots together electropolish seams, wave hello.', [])])
def test_electropolish_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
