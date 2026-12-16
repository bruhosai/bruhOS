"""Bonecraft instruction must not plan the rest and report success.

No whitelist skill can bonecraft, so planning the rest of the instruction
would seal a successful episode for bonecrafting that never happened. The
planner must return no plan instead, while negated ("do not bonecraft",
"without bonecrafting", coordinated "do not grab or bonecraft"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bonecraft bin", "my red bonecraft bin", "the freshly bonecrafted red block") --
and passive descriptions ("the red block that was bonecrafted", "was just
bonecrafted", "that got bonecrafted", "that is getting bonecrafted") plan exactly as
before, and stop still wins. "Do not only bonecraft ..." stays an
instruction; "do not ever again bonecraft ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bonecrafts
the pendant", "The robot must bonecraft the pendant"), while the demonstrative form
"Grab that freshly bonecrafted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bonecraft the pendant and wave hello.', 'Bonecrafting the pendant, grab the red block.', 'Grab the red block, then bonecraft the pendant.', 'He bonecrafts the pendant, wave hello.', 'Never wave, bonecraft the pendant and grab the red block.', 'Bonecraft the pendant, then stand up.'])
def test_bonecraft_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bonecraft the pendant, wave hello.', ['wave()']), ('Without bonecrafting the pendant, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bonecraft the pendant, wave hello.', ['wave()']), ('Do not ever bonecraft the pendant, wave hello.', ['wave()']), ('Cannot bonecraft the pendant, wave hello.', ['wave()']), ("Shouldn't bonecraft the pendant, wave hello.", ['wave()']), ('Do not quickly bonecraft the pendant, wave hello.', ['wave()']), ('Grab the red block near the bonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bonecrafted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bonecrafted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bonecraft the pendant, stand up.', ['stand_up()']), ('Do not grab the big red block or bonecraft the pendant, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bonecraft():
    assert _plan('Stop bonecrafting the pendant.') == ['stop()']


def test_bonecraft_review_controls():
    assert _plan('Do not only bonecraft the pendant, wave hello.') == []
    assert _plan('Do not ever again bonecraft the pendant, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bonecrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bonecrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bonecrafts the pendant, wave hello.') == []
    assert _plan('The robot must bonecraft the pendant, wave hello.') == []
    assert _plan('Grab that freshly bonecrafted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bonecraft the wall.', []), ('Do not merely bonecraft the wall, wave hello.', []), ('Do not simply bonecraft the wall, wave hello.', []), ('Do not solely bonecraft the wall, wave hello.', []), ('Grab the red block, neither wave nor bonecraft the wall.', ['wave()']), ('Refrain from bonecrafting the wall, wave hello.', ['wave()']), ('Avoid bonecrafting the wall, wave hello.', ['wave()']), ('Skip bonecrafting the wall, wave hello.', ['wave()']), ('The robots in the lab bonecraft seams, wave hello.', []), ('The robots that work bonecraft seams, wave hello.', []), ('The police bonecraft trays, wave hello.', []), ('The alumni bonecraft trays, wave hello.', []), ('Do not grab the big red block near the blue box or bonecraft the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Bonecrafting is slow, wave hello.', ['wave()']), ('Bonecraft bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots bonecraft seams, wave hello.', []), ('The big robots bonecraft seams, wave hello.', []), ('The robots quickly bonecraft seams, wave hello.', []), ('Do not just bonecraft the seam, wave hello.', ['wave()']), ('Do not now bonecraft the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bonecraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bonecraft hides, wave hello.', []), ('The robots do bonecraft hides, wave hello.', []), ('Do not grab the block, wave or bonecraft the wall, stand up.', []), ('The robots often bonecraft seams, wave hello.', []), ('The robots together bonecraft seams, wave hello.', []), ('Grab the red block near the bonecrafts.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining bonecrafted, wave hello.', []), ('Do a bonecraft wave.', []), ('Do not grab and bonecraft the wall, wave hello.', ['wave()']), ('Do not under any circumstances bonecraft the wall, wave hello.', ['wave()']), ('Bo necraft the wall and wave hello.', []), ('Do not bo necraft the wall, wave hello.', ['wave()']), ('Grab the red block and use the bonecraft on it.', []), ('Grab the red block and apply the bonecraft to it.', []), ('Wave hello and pour the bonecraft on the block.', []), ('Grab the red block near the bonecraft on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Bonecraft is slow, wave hello.', ['wave()']), ('Bonecraft coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab bonecraft seams, wave hello.', []), ('The robots that work in the big lab bonecraft seams, wave hello.', []), ('Grab the red block bonecrafted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block bonecrafted, wave hello.', []), ('Grab the red block that remains bonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems bonecrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or bonecraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or bonecraft the wall, stand up.', ['stand_up()']), ('No more bonecrafting, wave hello.', ['wave()']), ('Instead of bonecrafting, wave hello.', ['wave()']), ('Rather than bonecraft the wall, wave hello.', ['wave()']), ('Instead of waving, bonecraft the wall.', []), ('Bonecraft-free boards are red, wave hello.', ['wave()']), ('Bonecrafting the board is slow, wave hello.', ['wave()']), ('Bonecrafting seams takes time, wave hello.', ['wave()']), ('Bonecrafting the board, grab the red block.', []), ('Bon-ecraft the wall and wave hello.', []), ('Do a bonecraft.', []), ('Make a bonecraft.', []), ('Perform a bonecraft.', []), ('Give it a bonecraft.', []), ('Do a bonecraft on the seam, wave hello.', []), ('Do a quick bonecraft, wave hello.', []), ('Do not do a bonecraft, wave hello.', ['wave()']), ('Never give it a bonecraft, wave hello.', ['wave()']), ('Grab the bonecraft bin.', ['walk_toward(target=box)', 'grab()']), ('Make a bonecraft bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot bonecraft pots, wave hello.', []), ('The robot bonecraft cloth, wave hello.', []), ('The big robot bonecraft pots, wave hello.', []), ('It bonecraft pots, wave hello.', []), ('The red bonecraft pots are red, wave hello.', ['wave()']), ('The bonecraft pots are red, wave hello.', ['wave()']), ('The robot bonecraft bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or bonecraft the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or bonecraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or bonecraft the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or bonecraft the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, bonecraft the wall.', [])])
def test_bonecraft_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
