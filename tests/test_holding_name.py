"""Hardware bodies must name the held object like the sim does (holding="red_block"),
not the placeholder "object" — planners and trace readers match on that name."""

import threading

from bruhos.body.base import grabbed_name
from bruhos.body.eliza_bridge import ElizaBridgeBody
from bruhos.body.tonypi import TonyPiBody
from bruhos.schemas import Detection, LineReading


def test_grabbed_name_picks_nearest_grabbable():
    seen = [Detection("box", None, 0.0, 0.05),
            Detection("ball", "yellow", 1.0, 0.06),
            Detection("block", "blue", -4.0, 0.30),
            Detection("block", "red", 2.0, 0.10)]
    assert grabbed_name(seen) == "red_block"


def test_grabbed_name_falls_back_without_grabbable():
    assert grabbed_name([]) == "object"
    assert grabbed_name([Detection("box", None, 0.0, 0.2)]) == "object"


def _tonypi(seen):
    body = TonyPiBody.__new__(TonyPiBody)
    body.actions = {"grab": "move_up", "release": "put_down"}
    body.agc = type("AGC", (), {"runActionGroup": lambda self, group, **kw: None})()
    body.action_path = None
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body.frame = 0
    body.holding = None
    body._last_seen = []
    body.cap = type("Cap", (), {"read": lambda self: (True, object())})()
    body.detector = type("Det", (), {"detect": lambda self, frame: seen})()
    body.line = type("Line", (), {"read": lambda self, frame: LineReading()})()
    body.imu = None
    return body


def test_tonypi_grab_names_held_object():
    body = _tonypi([Detection("block", "red", 2.0, 0.10), Detection("box", None, 0.0, 0.30)])
    body.observe()
    assert body.act("grab") is True
    assert body.observe().holding == "red_block"
    assert body.act("release") is True
    assert body.observe().holding is None


def test_bridge_grab_names_held_object():
    body = ElizaBridgeBody.__new__(ElizaBridgeBody)
    body.actions = {"grab": "grab_group", "release": "release_group"}
    body.durations = {"grab_group": 0.0, "release_group": 0.0}
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body._closed = threading.Event()
    body._deadman = threading.Event()
    body._telemetry = {}
    body._entities = [{"label": "blue block", "x": 0.4, "y": 0.0},
                      {"label": "red block", "x": 0.1, "y": 0.0},
                      {"label": "box", "x": 0.05, "y": 0.0}]
    body.frame = 0
    body.holding = None
    body._last_seen = []
    body.fall_deg = 55.0
    body.forward_sign = 1
    body._send = lambda command, payload, preempt=False: {"ok": True}
    body.observe()
    assert body.act("grab") is True
    assert body.observe().holding == "red_block"
