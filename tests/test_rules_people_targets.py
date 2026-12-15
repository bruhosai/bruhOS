"""Face/person detections are look/find/approach targets for the rules planner.

schemas/obs.py documents "face" as a detection label and perception.py invites
YOLO/MediaPipe detectors, but RulesPlanner only resolved tabletop nouns, so
"look at the face" planned nothing even with a face in the observation.
People must still never become grab/kick/put targets.
"""
import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Detection, Observation

OBS = Observation(t=0.0, frame=1, objects=[
    Detection("face", None, 10.0, 0.8),
    Detection("person", None, -5.0, 1.2),
    Detection("block", "red", 0.0, 0.5),
])


def _plan(text):
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, OBS, [])]


@pytest.mark.parametrize("text,expected", [
    ("Look at the face.", [("look_at", {"target": "face"})]),
    ("Face the person.", [("look_at", {"target": "person"})]),
    ("Find the person.", [("detect", {"target": "person"})]),
    ("Find the face.", [("detect", {"target": "face"})]),
    ("Face the box.", [("look_at", {"target": "box"})]),
    ("Where is the face?", [("detect", {"target": "face"})]),
    ("Walk to the person.", [("walk_toward", {"target": "person"})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
])
def test_people_are_look_find_and_approach_targets(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text", [
    "Pick up the person.",
    "Grab the face.",
    "Put the person in the box.",
])
def test_people_are_never_manipulation_targets(text):
    assert _plan(text) == []
