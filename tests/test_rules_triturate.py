"""Triturate instruction must not plan the rest and report success.

No whitelist skill can triturate, so planning the rest of the instruction
would seal a successful episode for triturating that never happened. The
planner must return no plan instead, while negated ("do not triturate",
"without triturating", coordinated "do not grab or triturate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old triturate bin", "my red triturate bin", "the freshly triturated red block") --
and passive descriptions ("the red block that was triturated", "was just
triturated", "that got triturated", "that is getting triturated") plan exactly as
before, and stop still wins. "Do not only triturate ..." stays an
instruction; "do not ever again triturate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot triturates
the powder", "The robot must triturate the powder"), while the demonstrative form
"Grab that freshly triturated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Triturate the powder and wave hello.', 'Triturating the powder, grab the red block.', 'Grab the red block, then triturate the powder.', 'He triturates the powder, wave hello.', 'Never wave, triturate the powder and grab the red block.', 'Triturate the powder, then stand up.'])
def test_triturate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not triturate the powder, wave hello.', ['wave()']), ('Without triturating the powder, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never triturate the powder, wave hello.', ['wave()']), ('Do not ever triturate the powder, wave hello.', ['wave()']), ('Cannot triturate the powder, wave hello.', ['wave()']), ("Shouldn't triturate the powder, wave hello.", ['wave()']), ('Do not quickly triturate the powder, wave hello.', ['wave()']), ('Grab the red block near the triturate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red triturate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly triturated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old triturate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red triturate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was triturated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly triturated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got triturated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets triturated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting triturated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or triturate the powder, stand up.', ['stand_up()']), ('Do not grab the big red block or triturate the powder, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_triturate():
    assert _plan('Stop triturating the powder.') == ['stop()']


def test_triturate_review_controls():
    assert _plan('Do not only triturate the powder, wave hello.') == []
    assert _plan('Do not ever again triturate the powder, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now triturated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just triturated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot triturates the powder, wave hello.') == []
    assert _plan('The robot must triturate the powder, wave hello.') == []
    assert _plan('Grab that freshly triturated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or triturate the wall.', []), ('Do not merely triturate the wall, wave hello.', []), ('Do not simply triturate the wall, wave hello.', []), ('Do not solely triturate the wall, wave hello.', []), ('Do not grab or triturate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or triturate the wall, wave hello.', ['wave()']), ('The robots triturate seams, wave hello.', []), ('The big robots triturate seams, wave hello.', []), ('The robots quickly triturate seams, wave hello.', []), ('Do not just triturate the seam, wave hello.', ['wave()']), ('Do not now triturate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass triturate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children triturate hides, wave hello.', []), ('The robots do triturate hides, wave hello.', []), ('Do not grab the block, wave or triturate the wall, stand up.', [])])
def test_triturate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or triturate the wall.', []), ('Do not merely triturate the wall, wave hello.', []), ('Do not simply triturate the wall, wave hello.', []), ('Do not solely triturate the wall, wave hello.', []), ('Do not grab or triturate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or triturate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor triturate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from triturating the wall, wave hello.', ['wave()']), ('Avoid triturating the wall, wave hello.', ['wave()']), ('Skip triturating the wall, wave hello.', ['wave()']), ('The robots triturate seams, wave hello.', []), ('The big robots triturate seams, wave hello.', []), ('The robots quickly triturate seams, wave hello.', []), ('Do not just triturate the seam, wave hello.', ['wave()']), ('Do not now triturate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass triturate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children triturate hides, wave hello.', []), ('The robots do triturate hides, wave hello.', []), ('Do not grab the block, wave or triturate the wall, stand up.', []), ('The robots often triturate seams, wave hello.', []), ('The robots together triturate seams, wave hello.', [])])
def test_triturate_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or triturate the wall.', []), ('Do not merely triturate the wall, wave hello.', []), ('Do not simply triturate the wall, wave hello.', []), ('Do not solely triturate the wall, wave hello.', []), ('Do not grab or triturate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or triturate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor triturate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from triturating the wall, wave hello.', ['wave()']), ('Avoid triturating the wall, wave hello.', ['wave()']), ('Skip triturating the wall, wave hello.', ['wave()']), ('The robots in the lab triturate seams, wave hello.', []), ('The robots that work triturate seams, wave hello.', []), ('The police triturate trays, wave hello.', []), ('The alumni triturate trays, wave hello.', []), ('Do not grab the big red block near the blue box or triturate the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly triturated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently triturated.', ['walk_toward(target=red_block)', 'grab()']), ('Triturating is slow, wave hello.', ['wave()']), ('Triturate bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the triturates.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining triturated, wave hello.', []), ('Do a triturate wave.', []), ('Do not grab and triturate the wall, wave hello.', ['wave()']), ('Do not under any circumstances triturate the wall, wave hello.', ['wave()']), ('Tr iturate the wall and wave hello.', []), ('Do not tr iturate the wall, wave hello.', ['wave()']), ('Grab the red block and use the triturate on it.', []), ('Grab the red block and apply the triturate to it.', []), ('Wave hello and pour the triturate on the block.', []), ('Grab the red block near the triturate on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Triturate is slow, wave hello.', ['wave()']), ('Triturate coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab triturate seams, wave hello.', []), ('The robots that work in the big lab triturate seams, wave hello.', []), ('Grab the red block triturated yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block triturated, wave hello.', []), ('Grab the red block that remains triturated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems triturated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or triturate the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or triturate the wall, stand up.', ['stand_up()']), ('No more triturating, wave hello.', ['wave()']), ('Instead of triturating, wave hello.', ['wave()']), ('Rather than triturate the wall, wave hello.', ['wave()']), ('Instead of waving, triturate the wall.', []), ('Triturate-free boards are red, wave hello.', ['wave()']), ('The robots triturate seams, wave hello.', []), ('The big robots triturate seams, wave hello.', []), ('The robots quickly triturate seams, wave hello.', []), ('Do not just triturate the seam, wave hello.', ['wave()']), ('Do not now triturate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass triturate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children triturate hides, wave hello.', []), ('The robots do triturate hides, wave hello.', []), ('Do not grab the block, wave or triturate the wall, stand up.', []), ('The robots often triturate seams, wave hello.', []), ('The robots together triturate seams, wave hello.', [])])
def test_triturate_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
