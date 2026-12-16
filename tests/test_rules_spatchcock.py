"""Spatchcock instruction must not plan the rest and report success.

No whitelist skill can spatchcock, so planning the rest of the instruction
would seal a successful episode for spatchcocking that never happened. The
planner must return no plan instead, while negated ("do not spatchcock",
"without spatchcocking", coordinated "do not grab or spatchcock"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old spatchcock bin", "my red spatchcock bin", "the freshly spatchcocked red block") --
and passive descriptions ("the red block that was spatchcocked", "was just
spatchcocked", "that got spatchcocked", "that is getting spatchcocked") plan exactly as
before, and stop still wins. "Do not only spatchcock ..." stays an
instruction; "do not ever again spatchcock ..." does not. The noun
exemption never covers a subject verb phrase ("The robot spatchcocks
the chicken", "The robot must spatchcock the chicken"), while the demonstrative form
"Grab that freshly spatchcocked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Spatchcock the chicken and wave hello.', 'Spatchcocking the chicken, grab the red block.', 'Grab the red block, then spatchcock the chicken.', 'He spatchcocks the chicken, wave hello.', 'Never wave, spatchcock the chicken and grab the red block.', 'Spatchcock the chicken, then stand up.'])
def test_spatchcock_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not spatchcock the chicken, wave hello.', ['wave()']), ('Without spatchcocking the chicken, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never spatchcock the chicken, wave hello.', ['wave()']), ('Do not ever spatchcock the chicken, wave hello.', ['wave()']), ('Cannot spatchcock the chicken, wave hello.', ['wave()']), ("Shouldn't spatchcock the chicken, wave hello.", ['wave()']), ('Do not quickly spatchcock the chicken, wave hello.', ['wave()']), ('Grab the red block near the spatchcock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red spatchcock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly spatchcocked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old spatchcock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red spatchcock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was spatchcocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly spatchcocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got spatchcocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets spatchcocked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting spatchcocked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or spatchcock the chicken, stand up.', ['stand_up()']), ('Do not grab the big red block or spatchcock the chicken, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_spatchcock():
    assert _plan('Stop spatchcocking the chicken.') == ['stop()']


def test_spatchcock_review_controls():
    assert _plan('Do not only spatchcock the chicken, wave hello.') == []
    assert _plan('Do not ever again spatchcock the chicken, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now spatchcocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just spatchcocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot spatchcocks the chicken, wave hello.') == []
    assert _plan('The robot must spatchcock the chicken, wave hello.') == []
    assert _plan('Grab that freshly spatchcocked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or spatchcock the wall.', []), ('Do not merely spatchcock the wall, wave hello.', []), ('Do not simply spatchcock the wall, wave hello.', []), ('Do not grab or spatchcock the wall, wave hello.', ['wave()']), ('Do not grab the big red block or spatchcock the wall, wave hello.', ['wave()']), ('The robots spatchcock seams, wave hello.', []), ('The big robots spatchcock seams, wave hello.', []), ('The robots quickly spatchcock seams, wave hello.', []), ('Do not just spatchcock the seam, wave hello.', ['wave()']), ('Do not now spatchcock the seam, wave hello.', ['wave()']), ('Grab the red block near the glass spatchcock bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_spatchcock_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The children spatchcock oysters, wave hello.', []), ('The people spatchcock seams, wave hello.', []), ('Do not grab the block, wave or spatchcock the wall, stand up.', []), ('Grab the red block near the red shiny new bright big round small old heavy spatchcock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or spatchcock the wall, wave hello.', ['wave()']), ('Do not wave or spatchcock the wall, stand up.', ['stand_up()'])])
def test_spatchcock_irregular_plural_comma_clause_modifier_cap(text, expected):
    assert _plan(text) == expected
