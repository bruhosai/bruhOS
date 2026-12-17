"""Rules planner: \"track down <object>\" plans a detect, like \"find\"."""

from __future__ import annotations

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text: str, holding: str | None = None) -> list[tuple[str, str | None]]:
    plan = RulesPlanner().plan(
        text,
        Observation(t=0.0, frame=0, holding=holding),
        [],
    )
    return [(call.skill, call.args.get("target")) for call in plan]


@pytest.mark.parametrize(
    ("text", "target"),
    [
        ("Track down the red block", "red_block"),
        ("track down the blue ball", "blue_ball"),
        ("Please track down the green cube", "green_block"),
        ("Track down the yellow box", "yellow_box"),
        ("Can you track down the white line?", "white_line"),
    ],
)
def test_track_down_detects_target(text: str, target: str) -> None:
    assert _plan(text) == [("detect", target)]
    find_text = text.replace("Track down", "Find").replace("track down", "find")
    assert _plan(text) == _plan(find_text)


@pytest.mark.parametrize(
    "text",
    [
        "Track the red block",
        "I tracked down the red block",
        "Are you tracking down the red block?",
    ],
)
def test_track_without_down_plans_nothing(text: str) -> None:
    assert _plan(text) == []


def test_go_to_still_walks_toward() -> None:
    assert _plan("Go to the red block") == [("walk_toward", "red_block")]
