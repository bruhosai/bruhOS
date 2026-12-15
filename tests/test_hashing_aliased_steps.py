"""An episode whose steps list holds the same Step object twice can never
hold both positions' hashes, so seal() must refuse it instead of producing
a trace that verifies in memory but fails after a write/load round-trip.
"""

import copy
import tempfile

import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace import LocalSink, load_episode
from bruhos.trace.hashing import seal, verify_episode


def _step() -> Step:
    return Step(index=0, t=0.0, call={"skill": "wave", "args": {}},
                outcome={"status": "ok"}, obs_before={}, obs_after={})


def _episode(steps) -> Episode:
    return Episode(episode_id="e1", instruction="hi", brain="b", body="sim",
                   started_at=0.0, steps=steps)


def test_seal_refuses_aliased_steps_without_mutating():
    step = _step()
    ep = _episode([step, step])
    with pytest.raises(ValueError, match="same Step object"):
        seal(ep)
    assert step.hash == ""
    assert ep.trace_root == ""


def test_verify_episode_rejects_aliased_steps():
    # Claim the root/hashes that two distinct copies of the step produce;
    # the aliased episode shares one hash attribute, so it cannot hold the
    # first position's hash and must not verify.
    distinct = _episode([_step(), _step()])
    root = seal(distinct)
    step = _step()
    step.hash = distinct.steps[1].hash
    ep = _episode([step, step])
    ep.trace_root = root
    assert not verify_episode(ep)


def test_distinct_equal_steps_seal_and_roundtrip():
    ep = _episode([_step(), _step()])
    seal(ep)
    assert ep.steps[0].hash != ep.steps[1].hash
    assert verify_episode(ep)
    with tempfile.TemporaryDirectory() as td:
        loaded = load_episode(LocalSink(td).emit(ep)["path"])
    assert loaded.trace_root == ep.trace_root
    assert verify_episode(loaded)
