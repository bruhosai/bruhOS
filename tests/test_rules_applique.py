"""Applique instruction must not plan the rest and report success.

No whitelist skill can applique, so planning the rest of the instruction
would seal a successful episode for appliquing that never happened. The
planner must return no plan instead, while negated ("do not applique",
"without appliquing", coordinated "do not grab or applique"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
applique bin", "my red applique bin", "the freshly appliqued red block") --
and passive descriptions ("the red block that was appliqued", "was just
appliqued", "that got appliqued", "that is getting appliqued") plan exactly as
before, and stop still wins. "Do not only applique ..." stays an
instruction; "do not ever again applique ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Applique the patch and wave hello.', 'Appliquing the patch, grab the red block.', 'Grab the red block, then applique the patch.', 'He appliques the patch, wave hello.', 'Never wave, applique the patch and grab the red block.', 'Applique the patch, then stand up.'])
def test_applique_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not applique the patch, wave hello.', ['wave()']), ('Without appliquing the patch, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never applique the patch, wave hello.', ['wave()']), ('Do not ever applique the patch, wave hello.', ['wave()']), ('Cannot applique the patch, wave hello.', ['wave()']), ("Shouldn't applique the patch, wave hello.", ['wave()']), ('Do not quickly applique the patch, wave hello.', ['wave()']), ('Grab the red block near the applique bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red applique bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly appliqued red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new applique bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red applique bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was appliqued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly appliqued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got appliqued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets appliqued every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting appliqued.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or applique the patch, stand up.', ['stand_up()']), ('Do not grab the big red block or applique the patch, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_applique():
    assert _plan('Stop appliquing the patch.') == ['stop()']


def test_applique_review_controls():
    assert _plan('Do not only applique the patch, wave hello.') == []
    assert _plan('Do not ever again applique the patch, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright applique bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now appliqued.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just appliqued.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got appliqued.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again applique the patch, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot appliques the shirt, wave hello.', []), ('The robot must applique the shirt, wave hello.', []), ('My robot appliques the shirt, wave hello.', []), ('Grab that freshly appliqued red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again applique the shirt, wave hello.', ['wave()']), ('Do not only applique the shirt, wave hello.', []), ('Grab the red block near the big shiny new red applique bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just appliqued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now appliqued.', ['walk_toward(target=red_block)', 'grab()'])])
def test_applique_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or applique the wall.', []), ('Do not merely applique the wall, wave hello.', []), ('Do not simply applique the wall, wave hello.', []), ('Do not grab or applique the wall, wave hello.', ['wave()']), ('Do not grab the big red block or applique the wall, wave hello.', ['wave()']), ('The robots applique seams, wave hello.', []), ('The big robots applique seams, wave hello.', []), ('The robots quickly applique seams, wave hello.', []), ('Do not just applique the seam, wave hello.', ['wave()']), ('Do not now applique the seam, wave hello.', ['wave()']), ('Grab the red block near the glass applique bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_applique_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
