"""Sublime instruction must not plan the rest and report success.

No whitelist skill can sublime, so planning the rest of the instruction
would seal a successful episode for subliming that never happened. The
planner must return no plan instead, while negated ("do not sublime",
"without subliming", coordinated "do not grab or sublime"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sublime bin", "my red sublime bin", "the freshly sublimed red block") --
and passive descriptions ("the red block that was sublimed", "was just
sublimed", "that got sublimed", "that is getting sublimed") plan exactly as
before, and stop still wins. "Do not only sublime ..." stays an
instruction; "do not ever again sublime ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sublimes
the sulfur", "The robot must sublime the sulfur"), while the demonstrative form
"Grab that freshly sublimed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sublime the sulfur and wave hello.', 'Subliming the sulfur, grab the red block.', 'Grab the red block, then sublime the sulfur.', 'He sublimes the sulfur, wave hello.', 'Never wave, sublime the sulfur and grab the red block.', 'Sublime the sulfur, then stand up.'])
def test_sublime_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sublime the sulfur, wave hello.', ['wave()']), ('Without subliming the sulfur, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sublime the sulfur, wave hello.', ['wave()']), ('Do not ever sublime the sulfur, wave hello.', ['wave()']), ('Cannot sublime the sulfur, wave hello.', ['wave()']), ("Shouldn't sublime the sulfur, wave hello.", ['wave()']), ('Do not quickly sublime the sulfur, wave hello.', ['wave()']), ('Grab the red block near the sublime bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sublime bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sublimed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sublime bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sublime bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sublimed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sublimed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sublimed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sublimed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sublimed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sublime the sulfur, stand up.', ['stand_up()']), ('Do not grab the big red block or sublime the sulfur, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sublime():
    assert _plan('Stop subliming the sulfur.') == ['stop()']


def test_sublime_review_controls():
    assert _plan('Do not only sublime the sulfur, wave hello.') == []
    assert _plan('Do not ever again sublime the sulfur, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sublimed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sublimed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sublimes the sulfur, wave hello.') == []
    assert _plan('The robot must sublime the sulfur, wave hello.') == []
    assert _plan('Grab that freshly sublimed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sublime the wall.', []), ('Do not merely sublime the wall, wave hello.', []), ('Do not simply sublime the wall, wave hello.', []), ('Do not grab or sublime the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sublime the wall, wave hello.', ['wave()']), ('The robots sublime seams, wave hello.', []), ('The big robots sublime seams, wave hello.', []), ('The robots quickly sublime seams, wave hello.', []), ('Do not just sublime the seam, wave hello.', ['wave()']), ('Do not now sublime the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sublime bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_sublime_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
