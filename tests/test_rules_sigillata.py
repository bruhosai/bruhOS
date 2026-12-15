"""Sigillata instruction must not plan the rest and report success.

No whitelist skill can sigillata, so planning the rest of the instruction
would seal a successful episode for sigillataing that never happened. The
planner must return no plan instead, while negated ("do not sigillata",
"without sigillataing", coordinated "do not grab or sigillata"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sigillata bin", "my red sigillata bin", "the freshly sigillataed red block") --
and passive descriptions ("the red block that was sigillataed", "was just
sigillataed", "that got sigillataed", "that is getting sigillataed") plan exactly as
before, and stop still wins. "Do not only sigillata ..." stays an
instruction; "do not ever again sigillata ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sigillatas
the vessel", "The robot must sigillata the vessel"), while the demonstrative form
"Grab that freshly sigillataed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sigillata the vessel and wave hello.', 'Sigillataing the vessel, grab the red block.', 'Grab the red block, then sigillata the vessel.', 'He sigillatas the vessel, wave hello.', 'Never wave, sigillata the vessel and grab the red block.', 'Sigillata the vessel, then stand up.'])
def test_sigillata_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sigillata the vessel, wave hello.', ['wave()']), ('Without sigillataing the vessel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sigillata the vessel, wave hello.', ['wave()']), ('Do not ever sigillata the vessel, wave hello.', ['wave()']), ('Cannot sigillata the vessel, wave hello.', ['wave()']), ("Shouldn't sigillata the vessel, wave hello.", ['wave()']), ('Do not quickly sigillata the vessel, wave hello.', ['wave()']), ('Grab the red block near the sigillata bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sigillata bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sigillataed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sigillata bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sigillata bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sigillataed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sigillataed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sigillataed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sigillataed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sigillataed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sigillata the vessel, stand up.', ['stand_up()']), ('Do not grab the big red block or sigillata the vessel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sigillata():
    assert _plan('Stop sigillataing the vessel.') == ['stop()']


def test_sigillata_review_controls():
    assert _plan('Do not only sigillata the vessel, wave hello.') == []
    assert _plan('Do not ever again sigillata the vessel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sigillataed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sigillataed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sigillatas the vessel, wave hello.') == []
    assert _plan('The robot must sigillata the vessel, wave hello.') == []
    assert _plan('Grab that freshly sigillataed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sigillata the wall.', []), ('Do not merely sigillata the wall, wave hello.', []), ('Do not simply sigillata the wall, wave hello.', []), ('Do not solely sigillata the wall, wave hello.', []), ('Grab the red block, neither wave nor sigillata the wall.', ['wave()']), ('Refrain from sigillataing the wall, wave hello.', ['wave()']), ('Avoid sigillataing the wall, wave hello.', ['wave()']), ('Skip sigillataing the wall, wave hello.', ['wave()']), ('The robots in the lab sigillata seams, wave hello.', []), ('The robots that work sigillata seams, wave hello.', []), ('The police sigillata trays, wave hello.', []), ('The alumni sigillata trays, wave hello.', []), ('Do not grab the big red block near the blue box or sigillata the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sigillataed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently sigillataed.', ['walk_toward(target=red_block)', 'grab()']), ('Sigillataing is slow, wave hello.', ['wave()']), ('Sigillata bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots sigillata seams, wave hello.', []), ('The big robots sigillata seams, wave hello.', []), ('The robots quickly sigillata seams, wave hello.', []), ('Do not just sigillata the seam, wave hello.', ['wave()']), ('Do not now sigillata the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sigillata bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sigillata hides, wave hello.', []), ('The robots do sigillata hides, wave hello.', []), ('Do not grab the block, wave or sigillata the wall, stand up.', []), ('The robots often sigillata seams, wave hello.', []), ('The robots together sigillata seams, wave hello.', []), ('Grab the red block near the sigillatas.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining sigillataed, wave hello.', []), ('Do a sigillata wave.', []), ('Do not grab and sigillata the wall, wave hello.', ['wave()']), ('Do not under any circumstances sigillata the wall, wave hello.', ['wave()']), ('Si gillata the wall and wave hello.', []), ('Do not si gillata the wall, wave hello.', ['wave()']), ('Grab the red block and use the sigillata on it.', []), ('Grab the red block and apply the sigillata to it.', []), ('Wave hello and pour the sigillata on the block.', []), ('Grab the red block near the sigillata on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Sigillata is slow, wave hello.', ['wave()']), ('Sigillata coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab sigillata seams, wave hello.', []), ('The robots that work in the big lab sigillata seams, wave hello.', []), ('Grab the red block sigillataed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block sigillataed, wave hello.', []), ('Grab the red block that remains sigillataed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems sigillataed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or sigillata the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or sigillata the wall, stand up.', ['stand_up()']), ('No more sigillataing, wave hello.', ['wave()']), ('Instead of sigillataing, wave hello.', ['wave()']), ('Rather than sigillata the wall, wave hello.', ['wave()']), ('Instead of waving, sigillata the wall.', []), ('Sigillata-free boards are red, wave hello.', ['wave()']), ('Sigillataing the board is slow, wave hello.', ['wave()']), ('Sigillataing seams takes time, wave hello.', ['wave()']), ('Sigillataing the board, grab the red block.', []), ('Sig-illata the wall and wave hello.', []), ('Do a sigillata.', []), ('Make a sigillata.', []), ('Perform a sigillata.', []), ('Give it a sigillata.', []), ('Do a sigillata on the seam, wave hello.', []), ('Do a quick sigillata, wave hello.', []), ('Do not do a sigillata, wave hello.', ['wave()']), ('Never give it a sigillata, wave hello.', ['wave()']), ('Grab the sigillata bin.', ['walk_toward(target=box)', 'grab()']), ('Make a sigillata bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot sigillata pots, wave hello.', []), ('The robot sigillata cloth, wave hello.', []), ('The big robot sigillata pots, wave hello.', []), ('It sigillata pots, wave hello.', []), ('The red sigillata pots are red, wave hello.', ['wave()']), ('The sigillata pots are red, wave hello.', ['wave()']), ('The robot sigillata bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or sigillata the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or sigillata the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or sigillata the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or sigillata the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, sigillata the wall.', [])])
def test_sigillata_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
