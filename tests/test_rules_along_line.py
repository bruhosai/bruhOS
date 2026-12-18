"""Walking along the line is follow_line, not walk_toward("line").

"Follow the line" plans `follow_line`, but "Walk along the line" planned
`walk_toward(target="line")`. The line is a LineReading, never a Detection,
so the skill's scan can never find it and the robot turns a full revolution
before failing.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_along_the_line_follows_the_line():
    for text in ("Walk along the line.", "Go along the line.", "Walk on the line."):
        assert _plan(text) == [("follow_line", {})], text


def test_walk_to_an_object_is_unchanged():
    assert _plan("Walk to the box.") == [("walk_toward", {"target": "box"})]
