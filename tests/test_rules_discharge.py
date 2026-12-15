"""Discharge instruction must not plan the rest and report success.

No whitelist skill can discharge, so planning the rest of the instruction
would seal a successful episode for discharging that never happened. The
planner must return no plan instead, while negated ("do not discharge",
"without discharging", coordinated "do not grab or discharge"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old discharge bin", "my red discharge bin", "the freshly discharged red block") --
and passive descriptions ("the red block that was discharged", "was just
discharged", "that got discharged", "that is getting discharged") plan exactly as
before, and stop still wins. "Do not only discharge ..." stays an
instruction; "do not ever again discharge ..." does not. The noun
exemption never covers a subject verb phrase ("The robot discharges
the cloth", "The robot must discharge the cloth"), while the demonstrative form
"Grab that freshly discharged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Discharge the cloth and wave hello.', 'Discharging the cloth, grab the red block.', 'Grab the red block, then discharge the cloth.', 'He discharges the cloth, wave hello.', 'Never wave, discharge the cloth and grab the red block.', 'Discharge the cloth, then stand up.'])
def test_discharge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not discharge the cloth, wave hello.', ['wave()']), ('Without discharging the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never discharge the cloth, wave hello.', ['wave()']), ('Do not ever discharge the cloth, wave hello.', ['wave()']), ('Cannot discharge the cloth, wave hello.', ['wave()']), ("Shouldn't discharge the cloth, wave hello.", ['wave()']), ('Do not quickly discharge the cloth, wave hello.', ['wave()']), ('Grab the red block near the discharge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red discharge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly discharged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old discharge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red discharge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was discharged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly discharged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got discharged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets discharged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting discharged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or discharge the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or discharge the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_discharge():
    assert _plan('Stop discharging the cloth.') == ['stop()']


def test_discharge_review_controls():
    assert _plan('Do not only discharge the cloth, wave hello.') == []
    assert _plan('Do not ever again discharge the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now discharged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just discharged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot discharges the cloth, wave hello.') == []
    assert _plan('The robot must discharge the cloth, wave hello.') == []
    assert _plan('Grab that freshly discharged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or discharge the wall.', []), ('Do not merely discharge the wall, wave hello.', []), ('Do not simply discharge the wall, wave hello.', []), ('Do not solely discharge the wall, wave hello.', []), ('Do not grab or discharge the wall, wave hello.', ['wave()']), ('Do not grab the big red block or discharge the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor discharge the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from discharging the wall, wave hello.', ['wave()']), ('Avoid discharging the wall, wave hello.', ['wave()']), ('Skip discharging the wall, wave hello.', ['wave()']), ('The robots in the lab discharge seams, wave hello.', []), ('The robots that work discharge seams, wave hello.', []), ('The police discharge trays, wave hello.', []), ('The alumni discharge trays, wave hello.', []), ('Do not grab the big red block near the blue box or discharge the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly discharged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently discharged.', ['walk_toward(target=red_block)', 'grab()']), ('Discharging is slow, wave hello.', ['wave()']), ('Discharge bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the discharges.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining discharged, wave hello.', []), ('Do a discharge wave.', []), ('Do not grab and discharge the wall, wave hello.', ['wave()']), ('Do not under any circumstances discharge the wall, wave hello.', ['wave()']), ('Di scharge the wall and wave hello.', []), ('Do not di scharge the wall, wave hello.', ['wave()']), ('The robots discharge seams, wave hello.', []), ('The big robots discharge seams, wave hello.', []), ('The robots quickly discharge seams, wave hello.', []), ('Do not just discharge the seam, wave hello.', ['wave()']), ('Do not now discharge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass discharge bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children discharge hides, wave hello.', []), ('The robots do discharge hides, wave hello.', []), ('Do not grab the block, wave or discharge the wall, stand up.', []), ('The robots often discharge seams, wave hello.', []), ('The robots together discharge seams, wave hello.', [])])
def test_discharge_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
