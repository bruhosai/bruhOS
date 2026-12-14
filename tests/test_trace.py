import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Episode, Step
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import (ChainSink, LEROBOT_FEATURES, LocalSink, TraceWriter, load_episode,
                          merkle_root, to_lerobot_frames, verify_episode)


def _episode():
    return Runtime(SimBody(), RulesPlanner()).run("Put the red one in the box.")


def test_every_episode_has_a_root_and_verifies():
    ep = _episode()
    assert len(ep.trace_root) == 64 and all(s.hash for s in ep.steps)
    assert verify_episode(ep)


def test_roundtrip_and_tamper_detection(tmp_path):
    ep = _episode()
    d = LocalSink(tmp_path).emit(ep)["path"]
    loaded = load_episode(d)
    assert verify_episode(loaded) and loaded.trace_root == ep.trace_root
    loaded.steps[2].outcome["status"] = "failed"
    assert not verify_episode(loaded)


def test_failed_run_marked_successful_is_detected():
    ep = Runtime(SimBody(), RulesPlanner()).run("Do a backflip.")
    assert not ep.success and ep.end_reason == "no plan for instruction"
    ep.success, ep.end_reason, ep.falls, ep.recoveries = True, "completed", 0, 0
    assert not verify_episode(ep)


def test_outcome_header_edits_are_detected():
    ep = _episode()
    ep.success = not ep.success
    ep.falls += 1
    ep.recoveries += 1
    ep.plan = [{"skill": "wave", "args": {}}]
    assert not verify_episode(ep)


def test_empty_episodes_commit_their_own_header():
    a = Runtime(SimBody(), RulesPlanner()).run("Do a backflip.")
    b = Runtime(SimBody(), RulesPlanner()).run("Do a somersault.")
    assert a.steps == [] and b.steps == []
    assert a.trace_root != b.trace_root


def test_sealed_header_roundtrip_still_verifies(tmp_path):
    ep = _episode()
    d = LocalSink(tmp_path).emit(ep)["path"]
    loaded = load_episode(d)
    assert loaded.trace_root == ep.trace_root and verify_episode(loaded)


def test_reorder_changes_root():
    ep = _episode()
    leaves = [s.hash for s in ep.steps]
    assert merkle_root(leaves) != merkle_root(leaves[::-1])


def test_chain_payload_has_hashes_not_video():
    ep = _episode()
    p = ChainSink.anchor_payload(ep)
    assert p["trace_root"] == "0x" + ep.trace_root
    assert p["skillpack_hash"].startswith("sha256:")
    assert set(p) == {"episode_id", "trace_root", "skillpack_hash", "brain_version", "success", "n_steps"}


def test_lerobot_frames_match_features():
    ep = _episode()
    frames = to_lerobot_frames(ep, episode_index=3)
    assert len(frames) == len(ep.steps)
    for i, f in enumerate(frames):
        assert len(f["observation.state"]) == LEROBOT_FEATURES["observation.state"]["shape"][0]
        assert len(f["action"]) == LEROBOT_FEATURES["action"]["shape"][0]
        assert f["frame_index"] == i and f["episode_index"] == 3 and f["task"] == ep.instruction
    assert frames[-1]["next.done"] and frames[-1]["next.success"]


def test_load_episode_rejects_out_of_order_steps(tmp_path):
    def step(index, t):
        return Step(index=index, t=t, call={"skill": "wave", "args": {}},
                    outcome={"status": "ok", "detail": ""}, obs_before={})

    def episode(steps):
        return Episode(episode_id="ep", instruction="wave", brain="rules", body="sim",
                       started_at=100.0, ended_at=101.0, success=True, steps=steps)

    # Index order swapped: replay would export frame 0 for step 1.
    d = TraceWriter(tmp_path / "swapped").write(episode([step(1, 2.0), step(0, 1.0)]))
    with pytest.raises(ValueError, match="out of order"):
        load_episode(d)
    # Sequential indices but decreasing t: LeRobot timestamps would go negative.
    d = TraceWriter(tmp_path / "backwards").write(episode([step(0, 2.0), step(1, 1.0)]))
    with pytest.raises(ValueError, match="not monotonic"):
        load_episode(d)
    # Equal timestamps are legitimate and still load.
    d = TraceWriter(tmp_path / "equal").write(episode([step(0, 1.0), step(1, 1.0)]))
    assert [s.t for s in load_episode(d).steps] == [1.0, 1.0]
