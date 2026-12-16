"""Descale instruction must not plan the rest and report success.

No whitelist skill can descale, so planning the rest of the instruction
would seal a successful episode for descaling that never happened. The
planner must return no plan instead, while negated ("do not descale",
"without descaling", coordinated "do not grab or descale"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old descale bin", "my red descale bin", "the freshly descaled red block") --
and passive descriptions ("the red block that was descaled", "was just
descaled", "that got descaled", "that is getting descaled") plan exactly as
before, and stop still wins. "Do not only descale ..." stays an
instruction; "do not ever again descale ..." does not. The noun
exemption never covers a subject verb phrase ("The robot descales
the kettle", "The robot must descale the kettle"), while the demonstrative form
"Grab that freshly descaled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Descale the kettle and wave hello.', 'Descaling the kettle, grab the red block.', 'Grab the red block, then descale the kettle.', 'He descales the kettle, wave hello.', 'Never wave, descale the kettle and grab the red block.', 'Descale the kettle, then stand up.'])
def test_descale_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not descale the kettle, wave hello.', ['wave()']), ('Without descaling the kettle, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never descale the kettle, wave hello.', ['wave()']), ('Do not ever descale the kettle, wave hello.', ['wave()']), ('Cannot descale the kettle, wave hello.', ['wave()']), ("Shouldn't descale the kettle, wave hello.", ['wave()']), ('Do not quickly descale the kettle, wave hello.', ['wave()']), ('Grab the red block near the descale bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red descale bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly descaled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old descale bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red descale bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was descaled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly descaled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got descaled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets descaled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting descaled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or descale the kettle, stand up.', ['stand_up()']), ('Do not grab the big red block or descale the kettle, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_descale():
    assert _plan('Stop descaling the kettle.') == ['stop()']


def test_descale_review_controls():
    assert _plan('Do not only descale the kettle, wave hello.') == []
    assert _plan('Do not ever again descale the kettle, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now descaled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just descaled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot descales the kettle, wave hello.') == []
    assert _plan('The robot must descale the kettle, wave hello.') == []
    assert _plan('Grab that freshly descaled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots descale seams, wave hello.', []), ('The big robots descale seams, wave hello.', []), ('The robots quickly descale seams, wave hello.', []), ('Do not just descale the seam, wave hello.', ['wave()']), ('Do not now descale the seam, wave hello.', ['wave()']), ('Grab the red block near the glass descale bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_descale_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or descale the wall.', []), ('Do not merely descale the wall, wave hello.', []), ('Do not simply descale the wall, wave hello.', []), ('Do not grab or descale the wall, wave hello.', ['wave()']), ('Do not grab the big red block or descale the wall, wave hello.', ['wave()'])])
def test_descale_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
