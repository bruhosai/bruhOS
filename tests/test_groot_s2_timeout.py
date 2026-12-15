import math
import time

from bruhos.brain.adapters.groot_s2 import GR00TS2Planner
from bruhos.schemas import Observation

OBS = Observation(t=0.0, frame=1)


def test_hanging_reasoner_times_out_instead_of_blocking_forever():
    def slow(frame, text, obs):
        time.sleep(5)
        return ["detect"]

    start = time.monotonic()
    try:
        GR00TS2Planner(reasoner=slow, timeout=0.05).plan("Wave.", OBS, [])
    except TimeoutError as e:
        assert "did not return within" in str(e)
    else:
        raise AssertionError("expected TimeoutError")
    assert time.monotonic() - start < 2.0


def test_fast_reasoner_still_plans_with_frame():
    seen = []

    def reasoner(frame, text, obs):
        seen.append((frame, text))
        return ["detect", "grab"]

    plan = GR00TS2Planner(reasoner=reasoner, frame_provider=lambda: b"jpeg", timeout=5).plan("Grab it.", OBS, [])
    assert [c.skill for c in plan] == ["detect", "grab"]
    assert seen == [(b"jpeg", "Grab it.")]


def test_reasoner_error_propagates_unchanged():
    def boom(frame, text, obs):
        raise RuntimeError("inference server exploded")

    try:
        GR00TS2Planner(reasoner=boom, timeout=5).plan("Wave.", OBS, [])
    except RuntimeError as e:
        assert str(e) == "inference server exploded"
    else:
        raise AssertionError("expected RuntimeError")


def test_timeout_none_waits_and_invalid_timeout_rejected():
    def slow(frame, text, obs):
        time.sleep(0.05)
        return ["detect"]

    assert [c.skill for c in GR00TS2Planner(reasoner=slow, timeout=None).plan("Wave.", OBS, [])] == ["detect"]
    for bad in (0, -1, math.nan, math.inf, True, "5"):
        try:
            GR00TS2Planner(reasoner=slow, timeout=bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"timeout={bad!r} should be rejected")
