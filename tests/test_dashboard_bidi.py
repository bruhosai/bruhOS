from bruhos.brain import make_planner
from bruhos.dashboard import status_data
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import TraceWriter


def test_status_data_strips_bidi_controls_from_display_text(tmp_path):
    ep = Runtime(SimBody(), make_planner("rules")).run("Wave \u202ehello\u2066.")
    TraceWriter(tmp_path).write(ep)
    data = status_data(tmp_path)
    assert data["episodes"][0]["instruction"] == "Wave hello."
    # Sanitising is display-only: the sealed trace itself still verifies.
    assert data["episodes"][0]["verified"]
