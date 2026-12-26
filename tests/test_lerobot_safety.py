import ctypes
import math

import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace import TraceWriter, load_episode, to_lerobot_frames, verify_episode
from bruhos.trace.hashing import seal


def _make_ep(obs_before=None, times: tuple[float, ...] = (1.0,)) -> Episode:
    obs = {"imu": None, "line": None, "objects": None} if obs_before is None else obs_before
    steps = [
        Step(
            index=i,
            t=t,
            call={"skill": "stand", "args": {}},
            outcome={"status": "ok"},
            obs_before=obs,
            kind="skill",
            hash="b" * 64,
        )
        for i, t in enumerate(times)
    ]
    return Episode(episode_id="ep1", instruction="Stand.", brain="rules", body="sim", started_at=0.0, steps=steps, success=True)


@pytest.mark.parametrize("field", ["episode_index", "start_index"])
@pytest.mark.parametrize("bad_idx", [True, False, -1])
def test_to_lerobot_frames_rejects_bool_or_negative_indices(field, bad_idx):
    ep = _make_ep(obs_before={})
    with pytest.raises(ValueError, match=field):
        to_lerobot_frames(ep, **{field: bad_idx})


def test_to_lerobot_frames_handles_null_sections():
    frames = to_lerobot_frames(_make_ep(obs_before={"imu": None, "line": None, "objects": None}))
    assert len(frames) == 1
    assert frames[0]["observation.state"] == [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]


@pytest.mark.parametrize("bad_val", [float("nan"), float("inf"), float("-inf")])
@pytest.mark.parametrize(
    ("obs_before", "match"),
    [
        ({"imu": {"roll_deg": None}}, "imu.roll_deg"),
        ({"imu": {"pitch_deg": None}}, "imu.pitch_deg"),
        ({"line": {"offset": None}}, "line.offset"),
    ],
)
def test_to_lerobot_frames_rejects_non_finite_state_fields(bad_val, obs_before, match):
    section, inner = next(iter(obs_before.items()))
    key = next(iter(inner))
    ep = _make_ep(obs_before={section: {key: bad_val}})
    with pytest.raises(ValueError, match=match):
        to_lerobot_frames(ep)


@pytest.mark.parametrize("bad_t", [float("nan"), float("inf"), float("-inf")])
def test_to_lerobot_frames_rejects_non_finite_step_timestamps(bad_t):
    ep = _make_ep(obs_before={}, times=(0.0, bad_t))
    with pytest.raises(ValueError, match=r"step\.t"):
        to_lerobot_frames(ep)


def test_saved_trace_rejects_timestamp_diff_and_float32_overflow(tmp_path):
    # Reachable via standard JSON trace persistence: finite JSON floats seal, write, load, and verify,
    # yet overflow either float64 subtraction (-1e308 -> 1e308) or declared float32 range (1e39).
    for ep_id, times, obs, match in [
        ("ep_diff_inf", (-1e308, 1e308), {}, "timestamp"),
        ("ep_f32_time", (0.0, 1e39), {}, "timestamp"),
        ("ep_f32_roll", (0.0,), {"imu": {"roll_deg": 1e39}}, r"imu\.roll_deg"),
        ("ep_f32_pitch", (0.0,), {"imu": {"pitch_deg": -1e39}}, r"imu\.pitch_deg"),
        ("ep_f32_line", (0.0,), {"line": {"offset": 1e39}}, r"line\.offset"),
    ]:
        ep = _make_ep(obs_before=obs, times=times)
        ep.episode_id = ep_id
        seal(ep)
        loaded = load_episode(TraceWriter(tmp_path).write(ep))
        assert verify_episode(loaded)
        with pytest.raises(ValueError, match=match):
            to_lerobot_frames(loaded)

    # Boundary within float32 max (~3.4028235e38) stays finite after float32 conversion.
    ok_ep = _make_ep(obs_before={"imu": {"roll_deg": 3.4e38}}, times=(0.0, 3.4e38))
    ok_ep.episode_id = "ep_f32_ok"
    seal(ok_ep)
    loaded_ok = load_episode(TraceWriter(tmp_path).write(ok_ep))
    assert verify_episode(loaded_ok)
    frames = to_lerobot_frames(loaded_ok)
    assert math.isfinite(ctypes.c_float(frames[0]["observation.state"][0]).value)
    assert math.isfinite(ctypes.c_float(frames[1]["timestamp"]).value)
