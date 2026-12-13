"""A kneel/crouch/crawl instruction must not plan the plain action.

No whitelist skill kneels, crouches, or crawls: wave/walk_toward/grab/kick/
follow_line/stand_up take no posture/locomotion-mode argument. Before the
fix, "Kneel and wave hello." planned [wave] and "Crawl to the red block."
planned [walk_toward], so the episode reported success for kneeling/
crawling that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_kneel_crouch_crawl_instructions_have_no_plan():
    for text in [
        "Kneel and wave hello.",
        "Crouch, then walk to the red block.",
        "Crawl to the red block.",
        "Wave hello and kneel.",
        "Stand up and crouch.",
        "Kneeling, grab the red block.",
        "Kick the ball after crawling.",
        "Look at the red block and crouch.",
        "Grab the red block while kneeling.",
        "Follow the line, then crawl.",
        "Put the red block in the box, then kneel.",
        "Crouching, wave hello.",
        "Knelt, kick the ball.",
        "Crouched, wave hello.",
        "Crawled, grab the red block.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not kneel, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without crouching.") == [("wave", {})]
    assert _plan("Grab the red block, never crawl.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No kneeling, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not crouch, wave hello.") == [("wave", {})]
    assert _plan("Without crawling, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop crawling.") == [("stop", {})]
