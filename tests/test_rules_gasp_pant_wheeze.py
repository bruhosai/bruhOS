"""A gasp/pant/wheeze instruction must not plan the plain action.

No whitelist skill gasps, pants, or wheezes: wave/walk_toward/grab/kick/
follow_line/stand_up take no breathing/vocalisation argument. Before the
fix, "Gasp and wave hello." planned [wave] and "Pant, then walk to the
red block." planned [walk_toward], so the episode reported success for
gasping/panting that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_gasp_pant_wheeze_instructions_have_no_plan():
    for text in [
        "Gasp and wave hello.",
        "Pant, then walk to the red block.",
        "Wheeze and wave hello.",
        "Wave hello and gasp.",
        "Stand up and pant.",
        "Gasping, grab the red block.",
        "Kick the ball after wheezing.",
        "Look at the red block and gasp.",
        "Grab the red block while panting.",
        "Follow the line, then wheeze.",
        "Put the red block in the box, then gasp.",
        "Panting, wave hello.",
        "Gasped, kick the ball.",
        "Wheezed, wave hello.",
        "Panted, grab the red block.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not gasp, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without panting.") == [("wave", {})]
    assert _plan("Grab the red block, never wheeze.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No gasping, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not pant, wave hello.") == [("wave", {})]
    assert _plan("Without wheezing, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop gasping.") == [("stop", {})]
