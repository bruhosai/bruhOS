from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import to_lerobot_frames


def test_successful_stop_frame_is_status_ok():
    ep = Runtime(SimBody(), RulesPlanner()).run("Stop.")
    assert ep.success

    frames = to_lerobot_frames(ep)

    assert len(frames) == 1
    assert frames[0]["action"][1] == 1.0
    assert frames[0]["next.done"] and frames[0]["next.success"]
