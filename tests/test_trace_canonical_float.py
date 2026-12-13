"""Canonical JSON must not depend on Python's int/float distinction.

JSON has one number type: a JavaScript round-trip (JSON.parse + JSON.stringify,
as any dashboard/IPFS consumer would do) rewrites 1.0 as 1 and -0.0 as 0. Every
sealed step carries integral floats (Imu roll/pitch 0.0, Detection confidence
1.0), so hashing Python's "1.0" spelling made an untouched trace verify as
TAMPERED after such a round-trip.
"""

import json

from bruhos.schemas import Episode, Step
from bruhos.trace import canonical, verify_episode
from bruhos.trace.hashing import seal


def _js_roundtrip(obj):
    """What JSON.parse + JSON.stringify in JS, then json.loads in Python, yields."""
    if isinstance(obj, float) and obj.is_integer():
        return int(obj)
    if isinstance(obj, dict):
        return {k: _js_roundtrip(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_js_roundtrip(v) for v in obj]
    return obj


def test_canonical_integral_float_matches_int():
    assert canonical({"a": 1.0, "b": [0.0, -0.0, 2.0]}) == canonical({"a": 1, "b": [0, 0, 2]})
    assert canonical({"a": 1.0}) == b'{"a":1}'


def test_canonical_keeps_non_integral_and_bool_distinct():
    assert canonical({"a": 1.5}) == b'{"a":1.5}'
    assert canonical({"a": True}) != canonical({"a": 1})


def test_sealed_episode_verifies_after_js_json_roundtrip():
    ep = Episode(episode_id="ep1", instruction="wave", brain="rules", body="sim",
                 started_at=1.0)
    ep.steps.append(Step(
        index=0, t=1.0,
        call={"skill": "wave", "args": {}},
        outcome={"status": "ok", "detail": "", "data": {}},
        obs_before={"t": 1.0, "frame": 1, "objects": [
            {"label": "block", "color": "red", "bearing_deg": 0.0,
             "distance_m": None, "confidence": 1.0, "name": "red_block"}],
            "imu": {"roll_deg": 0.0, "pitch_deg": -0.0, "fallen": False,
                    "fell_forward": None},
            "line": {"visible": False, "offset": 0.0}, "holding": None},
    ))
    seal(ep)
    assert verify_episode(ep)

    # Persist + a JS consumer re-serializes the JSON, then Python loads it back.
    wire = json.loads(json.dumps({"header": ep.header(),
                                  "steps": [s.to_dict() for s in ep.steps]}))
    wire = _js_roundtrip(wire)
    loaded = Episode(
        episode_id=wire["header"]["episode_id"], instruction=wire["header"]["instruction"],
        brain=wire["header"]["brain"], body=wire["header"]["body"],
        started_at=wire["header"]["started_at"],
        skillpack_hash=wire["header"]["skillpack_hash"],
        trace_root=wire["header"]["trace_root"],
        steps=[Step(index=s["index"], t=s["t"], call=s["call"], outcome=s["outcome"],
                    obs_before=s["obs_before"], obs_after=s["obs_after"],
                    kind=s["kind"], hash=s["hash"]) for s in wire["steps"]],
    )
    assert verify_episode(loaded)
