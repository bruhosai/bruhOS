"""Counting instructions plan a bare detect, which reports the visible count.

On base, "Count the blocks." and "How many blocks do you see?" returned no
plan: the plural noun does not resolve through _target, so the see branch
never fires and there is no count branch at all.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation, SkillCall

OBS = Observation(t=0.0, frame=0)


def _plan(text):
    return RulesPlanner().plan(text, OBS, [])


def test_count_the_blocks_detects_without_a_target():
    assert _plan("Count the blocks.") == [SkillCall("detect")]


def test_how_many_blocks_do_you_see_detects_without_a_target():
    assert _plan("How many blocks do you see?") == [SkillCall("detect")]


def test_how_many_red_objects_detects_without_a_target():
    assert _plan("How many red objects are there?") == [SkillCall("detect")]


def test_count_to_ten_is_not_a_count_of_objects():
    assert _plan("Count to ten.") == []


def test_count_scoped_to_the_box_stays_unplanned():
    # detect only sees objects outside the box, so it cannot answer this.
    assert _plan("How many blocks are in the box?") == []


def test_find_a_named_target_still_scans_for_it():
    assert _plan("Find the green block.") == [SkillCall("detect", {"target": "green_block"})]
