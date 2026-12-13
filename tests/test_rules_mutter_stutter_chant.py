"""A mutter/stutter/chant instruction must not plan the plain action.

No whitelist skill mutters, stutters, or chants: wave/walk_toward/grab/kick/
follow_line/stand_up take no speech argument. Before the fix, "Mutter and
wave hello." planned [wave] and the episode reported success for muttering
that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_mutter_stutter_chant_instructions_have_no_plan():
    for text in [
        "Mutter and wave hello.",
        "Stutter, then walk to the red block.",
        "Chant and wave hello.",
        "Wave hello and mutter.",
        "Stand up and chant.",
        "Muttering, grab the red block.",
        "Kick the ball after stuttering.",
        "Look at the red block and chant.",
        "Grab the red block while muttering.",
        "Follow the line, then stutter.",
        "Put the red block in the box, then chant.",
        "Chanting, wave hello.",
        "Muttered, kick the ball.",
        "Stuttered, wave hello.",
        "Chanted, grab the red block.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not mutter, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without chanting.") == [("wave", {})]
    assert _plan("Grab the red block, never stutter.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No muttering, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not chant, wave hello.") == [("wave", {})]
    assert _plan("Without stuttering, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop chanting.") == [("stop", {})]
