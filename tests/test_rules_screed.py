"""Screed instruction must not plan the rest and report success.

No whitelist skill can screed, so planning the rest of the instruction
would seal a successful episode for screeding that never happened. The
planner must return no plan instead, while negated ("do not screed",
"without screeding", coordinated "do not grab or screed"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old screed bin", "my red screed bin", "the freshly screeded red block") --
and passive descriptions ("the red block that was screeded", "was just
screeded", "that got screeded", "that is getting screeded") plan exactly as
before, and stop still wins. "Do not only screed ..." stays an
instruction; "do not ever again screed ..." does not. The noun
exemption never covers a subject verb phrase ("The robot screeds
the concrete", "The robot must screed the concrete"), while the demonstrative form
"Grab that freshly screeded red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Screed the concrete and wave hello.', 'Screeding the concrete, grab the red block.', 'Grab the red block, then screed the concrete.', 'He screeds the concrete, wave hello.', 'Never wave, screed the concrete and grab the red block.', 'Screed the concrete, then stand up.'])
def test_screed_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not screed the concrete, wave hello.', ['wave()']), ('Without screeding the concrete, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never screed the concrete, wave hello.', ['wave()']), ('Do not ever screed the concrete, wave hello.', ['wave()']), ('Cannot screed the concrete, wave hello.', ['wave()']), ("Shouldn't screed the concrete, wave hello.", ['wave()']), ('Do not quickly screed the concrete, wave hello.', ['wave()']), ('Grab the red block near the screed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red screed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly screeded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old screed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red screed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was screeded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly screeded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got screeded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets screeded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting screeded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or screed the concrete, stand up.', ['stand_up()']), ('Do not grab the big red block or screed the concrete, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_screed():
    assert _plan('Stop screeding the concrete.') == ['stop()']


def test_screed_review_controls():
    assert _plan('Do not only screed the concrete, wave hello.') == []
    assert _plan('Do not ever again screed the concrete, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now screeded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just screeded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot screeds the concrete, wave hello.') == []
    assert _plan('The robot must screed the concrete, wave hello.') == []
    assert _plan('Grab that freshly screeded red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or screed the wall.', []), ('Do not merely screed the wall, wave hello.', []), ('Do not simply screed the wall, wave hello.', []), ('Do not grab or screed the wall, wave hello.', ['wave()']), ('Do not grab the big red block or screed the wall, wave hello.', ['wave()']), ('The robots screed seams, wave hello.', []), ('The big robots screed seams, wave hello.', []), ('The robots quickly screed seams, wave hello.', []), ('Do not just screed the seam, wave hello.', ['wave()']), ('Do not now screed the seam, wave hello.', ['wave()']), ('Grab the red block near the glass screed bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_screed_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The children screed oysters, wave hello.', []), ('The people screed seams, wave hello.', []), ('Do not grab the block, wave or screed the wall, stand up.', []), ('Grab the red block near the red shiny new bright big round small old heavy screed bin.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or screed the wall, wave hello.', ['wave()']), ('Do not wave or screed the wall, stand up.', ['stand_up()'])])
def test_screed_irregular_plural_comma_clause_modifier_cap(text, expected):
    assert _plan(text) == expected
