"""Harden instruction must not plan the rest and report success.

No whitelist skill can harden, so planning the rest of the instruction
would seal a successful episode for hardening that never happened. The
planner must return no plan instead, while negated ("do not harden",
"without hardening", coordinated "do not grab or harden"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
harden bin", "my red harden bin", "the freshly hardened red block") --
and passive descriptions ("the red block that was hardened", "was just
hardened", "that got hardened", "that is getting hardened") plan exactly as
before, and stop still wins. "Do not only harden ..." stays an
instruction; "do not ever again harden ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Harden the steel and wave hello.', 'Hardening the steel, grab the red block.', 'Grab the red block, then harden the steel.', 'He hardens the steel, wave hello.', 'Never wave, harden the steel and grab the red block.', 'Harden the steel, then stand up.'])
def test_harden_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not harden the steel, wave hello.', ['wave()']), ('Without hardening the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never harden the steel, wave hello.', ['wave()']), ('Do not ever harden the steel, wave hello.', ['wave()']), ('Cannot harden the steel, wave hello.', ['wave()']), ("Shouldn't harden the steel, wave hello.", ['wave()']), ('Do not quickly harden the steel, wave hello.', ['wave()']), ('Grab the red block near the harden bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red harden bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly hardened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new harden bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red harden bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was hardened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly hardened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got hardened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets hardened every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting hardened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or harden the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or harden the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_harden():
    assert _plan('Stop hardening the steel.') == ['stop()']


def test_harden_review_controls():
    assert _plan('Do not only harden the steel, wave hello.') == []
    assert _plan('Do not ever again harden the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright harden bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now hardened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just hardened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got hardened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again harden the steel, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot hardens the clay, wave hello.', []), ('The robot must harden the clay, wave hello.', []), ('My robot hardens the clay, wave hello.', []), ('Grab that freshly hardened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again harden the clay, wave hello.', ['wave()']), ('Do not only harden the clay, wave hello.', []), ('Grab the red block near the big shiny new red harden bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just hardened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now hardened.', ['walk_toward(target=red_block)', 'grab()'])])
def test_harden_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or harden the wall.', []), ('Do not merely harden the wall, wave hello.', []), ('Do not simply harden the wall, wave hello.', []), ('Do not grab or harden the wall, wave hello.', ['wave()']), ('Do not grab the big red block or harden the wall, wave hello.', ['wave()']), ('The robots harden seams, wave hello.', []), ('The big robots harden seams, wave hello.', []), ('The robots quickly harden seams, wave hello.', []), ('Do not just harden the seam, wave hello.', ['wave()']), ('Do not now harden the seam, wave hello.', ['wave()']), ('Grab the red block near the glass harden bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_harden_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
