import threading

from bruhos.body.tonypi import TonyPiBody


def test_close_waits_for_halt_stand_group():
    started, release, finished = threading.Event(), threading.Event(), threading.Event()

    class AGC:
        def stopAction(self):
            pass

        def runActionGroup(self, group):
            assert group == "stand"
            started.set()
            release.wait(5)
            finished.set()

    body = object.__new__(TonyPiBody)  # no hardware: wire only what halt()/close() touch
    body.agc, body.actions, body.cap, body.imu = AGC(), {"stand": "stand"}, None, None
    body._halted = threading.Event()
    body._stand_threads = []

    body.halt()
    assert started.wait(2)
    closer = threading.Thread(target=body.close)
    closer.start()
    closer.join(0.3)
    assert closer.is_alive() and not finished.is_set()  # close must not return mid-stand
    release.set()
    closer.join(2)
    assert finished.is_set() and not closer.is_alive()
