"""Kern instruction must not plan the rest and report success.

No whitelist skill can kern, so planning the rest of the instruction
would seal a successful episode for kerning that never happened. The
planner must return no plan instead, while negated ("do not kern",
"without kerning", coordinated "do not grab or kern"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old kern bin", "my red kern bin", "the freshly kerned red block") --
and passive descriptions ("the red block that was kerned", "was just
kerned", "that got kerned", "that is getting kerned") plan exactly as
before, and stop still wins. "Do not only kern ..." stays an
instruction; "do not ever again kern ..." does not. The noun
exemption never covers a subject verb phrase ("The robot kerns
the text", "The robot must kern the text"), while the demonstrative form
"Grab that freshly kerned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Kern the text and wave hello.', 'Kerning the text, grab the red block.', 'Grab the red block, then kern the text.', 'He kerns the text, wave hello.', 'Never wave, kern the text and grab the red block.', 'Kern the text, then stand up.'])
def test_kern_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not kern the text, wave hello.', ['wave()']), ('Without kerning the text, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never kern the text, wave hello.', ['wave()']), ('Do not ever kern the text, wave hello.', ['wave()']), ('Cannot kern the text, wave hello.', ['wave()']), ("Shouldn't kern the text, wave hello.", ['wave()']), ('Do not quickly kern the text, wave hello.', ['wave()']), ('Grab the red block near the kern bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red kern bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly kerned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old kern bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red kern bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was kerned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly kerned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got kerned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets kerned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting kerned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or kern the text, stand up.', ['stand_up()']), ('Do not grab the big red block or kern the text, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_kern():
    assert _plan('Stop kerning the text.') == ['stop()']


def test_kern_review_controls():
    assert _plan('Do not only kern the text, wave hello.') == []
    assert _plan('Do not ever again kern the text, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now kerned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just kerned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot kerns the text, wave hello.') == []
    assert _plan('The robot must kern the text, wave hello.') == []
    assert _plan('Grab that freshly kerned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or kern the wall.', []), ('Do not merely kern the wall, wave hello.', []), ('Do not simply kern the wall, wave hello.', []), ('Do not grab or kern the wall, wave hello.', ['wave()']), ('Do not grab the big red block or kern the wall, wave hello.', ['wave()']), ('The robots kern seams, wave hello.', []), ('The big robots kern seams, wave hello.', []), ('The robots quickly kern seams, wave hello.', []), ('Do not just kern the seam, wave hello.', ['wave()']), ('Do not now kern the seam, wave hello.', ['wave()']), ('Grab the red block near the glass kern bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_kern_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
