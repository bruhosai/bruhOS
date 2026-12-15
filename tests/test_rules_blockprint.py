"""Blockprint instruction must not plan the rest and report success.

No whitelist skill can blockprint, so planning the rest of the instruction
would seal a successful episode for blockprinting that never happened. The
planner must return no plan instead, while negated ("do not blockprint",
"without blockprinting", coordinated "do not grab or blockprint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old blockprint bin", "my red blockprint bin", "the freshly blockprinted red block") --
and passive descriptions ("the red block that was blockprinted", "was just
blockprinted", "that got blockprinted", "that is getting blockprinted") plan exactly as
before, and stop still wins. "Do not only blockprint ..." stays an
instruction; "do not ever again blockprint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot blockprints
the cloth", "The robot must blockprint the cloth"), while the demonstrative form
"Grab that freshly blockprinted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Blockprint the cloth and wave hello.', 'Blockprinting the cloth, grab the red block.', 'Grab the red block, then blockprint the cloth.', 'He blockprints the cloth, wave hello.', 'Never wave, blockprint the cloth and grab the red block.', 'Blockprint the cloth, then stand up.'])
def test_blockprint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not blockprint the cloth, wave hello.', ['wave()']), ('Without blockprinting the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never blockprint the cloth, wave hello.', ['wave()']), ('Do not ever blockprint the cloth, wave hello.', ['wave()']), ('Cannot blockprint the cloth, wave hello.', ['wave()']), ("Shouldn't blockprint the cloth, wave hello.", ['wave()']), ('Do not quickly blockprint the cloth, wave hello.', ['wave()']), ('Grab the red block near the blockprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red blockprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly blockprinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old blockprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red blockprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was blockprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly blockprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got blockprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets blockprinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting blockprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or blockprint the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or blockprint the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blockprint():
    assert _plan('Stop blockprinting the cloth.') == ['stop()']


def test_blockprint_review_controls():
    assert _plan('Do not only blockprint the cloth, wave hello.') == []
    assert _plan('Do not ever again blockprint the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now blockprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just blockprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot blockprints the cloth, wave hello.') == []
    assert _plan('The robot must blockprint the cloth, wave hello.') == []
    assert _plan('Grab that freshly blockprinted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or blockprint the wall.', []), ('Do not merely blockprint the wall, wave hello.', []), ('Do not simply blockprint the wall, wave hello.', []), ('Do not solely blockprint the wall, wave hello.', []), ('Grab the red block, neither wave nor blockprint the wall.', ['wave()']), ('Refrain from blockprinting the wall, wave hello.', ['wave()']), ('Avoid blockprinting the wall, wave hello.', ['wave()']), ('Skip blockprinting the wall, wave hello.', ['wave()']), ('The robots in the lab blockprint seams, wave hello.', []), ('The robots that work blockprint seams, wave hello.', []), ('The police blockprint trays, wave hello.', []), ('The alumni blockprint trays, wave hello.', []), ('Do not grab the big red block near the blue box or blockprint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly blockprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently blockprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Blockprinting is slow, wave hello.', ['wave()']), ('Blockprint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots blockprint seams, wave hello.', []), ('The big robots blockprint seams, wave hello.', []), ('The robots quickly blockprint seams, wave hello.', []), ('Do not just blockprint the seam, wave hello.', ['wave()']), ('Do not now blockprint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass blockprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children blockprint hides, wave hello.', []), ('The robots do blockprint hides, wave hello.', []), ('Do not grab the block, wave or blockprint the wall, stand up.', []), ('The robots often blockprint seams, wave hello.', []), ('The robots together blockprint seams, wave hello.', [])])
def test_blockprint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or blockprint the wall.', []), ('Do not merely blockprint the wall, wave hello.', []), ('Do not simply blockprint the wall, wave hello.', []), ('Do not solely blockprint the wall, wave hello.', []), ('Do not grab or blockprint the wall, wave hello.', ['wave()']), ('Do not grab the big red block or blockprint the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor blockprint the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from blockprinting the wall, wave hello.', ['wave()']), ('Avoid blockprinting the wall, wave hello.', ['wave()']), ('Skip blockprinting the wall, wave hello.', ['wave()']), ('The robots in the lab blockprint seams, wave hello.', []), ('The robots that work blockprint seams, wave hello.', []), ('The police blockprint trays, wave hello.', []), ('The alumni blockprint trays, wave hello.', []), ('Do not grab the big red block near the blue box or blockprint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly blockprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently blockprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Blockprinting is slow, wave hello.', ['wave()']), ('Blockprint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the blockprints.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining blockprinted, wave hello.', []), ('Do a blockprint wave.', []), ('Do not grab and blockprint the wall, wave hello.', ['wave()']), ('Do not under any circumstances blockprint the wall, wave hello.', ['wave()']), ('Bl ockprint the wall and wave hello.', []), ('Do not bl ockprint the wall, wave hello.', ['wave()']), ('Grab the red block and use the blockprint on it.', []), ('Grab the red block and apply the blockprint to it.', []), ('Wave hello and pour the blockprint on the block.', []), ('Grab the red block near the blockprint on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots blockprint seams, wave hello.', []), ('The big robots blockprint seams, wave hello.', []), ('The robots quickly blockprint seams, wave hello.', []), ('Do not just blockprint the seam, wave hello.', ['wave()']), ('Do not now blockprint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass blockprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children blockprint hides, wave hello.', []), ('The robots do blockprint hides, wave hello.', []), ('Do not grab the block, wave or blockprint the wall, stand up.', []), ('The robots often blockprint seams, wave hello.', []), ('The robots together blockprint seams, wave hello.', [])])
def test_blockprint_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
