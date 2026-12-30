"""A stop *instruction* ends one episode; it must not brick the next one.

The stop skill halts the body, but Runtime's own stop latch is never set, so
nothing ever resumes the body: a second instruction on the same Runtime fails
every primitive with "body could not run ..." even though the operator never
pressed the e-stop. The operator latch (Runtime.stop()) must still hold until
reset_stop() is called explicitly.
"""

from bruhos.brain import make_planner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


def test_episode_after_a_stop_instruction_can_move_again():
    rt = Runtime(SimBody(), make_planner("rules"))
    assert rt.run("Stop.").success
    ep = rt.run("Wave hello.")
    assert ep.success, ep.end_reason


def test_operator_stop_latch_still_blocks_until_reset():
    rt = Runtime(SimBody(), make_planner("rules"))
    rt.stop()
    ep = rt.run("Wave hello.")
    assert not ep.success and ep.end_reason == "stopped"
    rt.reset_stop()
    assert rt.run("Wave hello.").success


def test_external_halt_is_not_cleared_by_a_new_episode():
    body = SimBody()
    rt = Runtime(body, make_planner("rules"))
    body.halt()  # external safety code, never the stop skill
    ep = rt.run("Wave hello.")
    assert not ep.success
    assert body._halted.is_set()
