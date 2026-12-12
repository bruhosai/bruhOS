"""LeRobot frame indices must be usable int64 dataset positions.

episode_index/start_index were copied into frames unchecked: -1, 1.5, True
or "3" produced frames whose declared-int64 episode_index/index no dataset
reader can align (and start_index="3" crashed on start_index + i), while an
episode with no exportable steps silently hid the bad index entirely.
"""

import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace import to_lerobot_frames


def _episode(steps=1):
    return Episode(
        episode_id="ep-indices", instruction="Wave.", brain="rules", body="sim",
        started_at=0.0, success=True,
        steps=[Step(index=i, t=float(i), call={"skill": "wave", "args": {}},
                    outcome={"status": "ok"}, obs_before={}, kind="skill", hash="ab")
               for i in range(steps)],
    )


@pytest.mark.parametrize("kw", [
    {"episode_index": -1}, {"episode_index": 1.5}, {"episode_index": True},
    {"episode_index": "3"}, {"episode_index": None},
    {"start_index": -5}, {"start_index": 2.5}, {"start_index": False},
    {"start_index": "3"}, {"start_index": None},
])
def test_unusable_lerobot_index_is_rejected(kw):
    with pytest.raises(ValueError, match="lerobot .*_index"):
        to_lerobot_frames(_episode(), **kw)


def test_unusable_index_is_rejected_even_without_steps():
    with pytest.raises(ValueError, match="episode_index"):
        to_lerobot_frames(_episode(steps=0), episode_index=-1)


def test_valid_indices_are_copied_to_frames():
    frames = to_lerobot_frames(_episode(steps=2), episode_index=3, start_index=10)
    assert [(f["frame_index"], f["episode_index"], f["index"]) for f in frames] == [(0, 3, 10), (1, 3, 11)]
