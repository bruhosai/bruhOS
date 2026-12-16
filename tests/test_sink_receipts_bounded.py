"""SinkDispatcher receipts are a bounded diagnostic tail, not a growing log."""

from bruhos.schemas import Episode
from bruhos.trace.sinks import Sink, SinkDispatcher


def _episode(i):
    return Episode(episode_id=f"ep-{i}", instruction="wave", brain="rules",
                   body="sim", started_at=0.0)


class _OkSink(Sink):
    name = "ok"

    def emit(self, ep):
        return {"path": ep.episode_id}


class _FailingSink(Sink):
    name = "failing"

    def emit(self, ep):
        raise RuntimeError("boom")


def test_receipts_keep_only_the_most_recent():
    dispatcher = SinkDispatcher([_OkSink()])
    try:
        for i in range(200):
            dispatcher.submit(_episode(i))
        assert dispatcher.flush(5)
    finally:
        dispatcher.close()
    assert len(dispatcher.receipts) == SinkDispatcher.RECEIPTS_KEPT
    assert dispatcher.receipts[0][0] == "ep-72"
    assert dispatcher.receipts[-1][0] == "ep-199"


def test_error_receipts_are_bounded_too():
    dispatcher = SinkDispatcher([_FailingSink()])
    try:
        for i in range(130):
            dispatcher.submit(_episode(i))
        assert dispatcher.flush(5)
    finally:
        dispatcher.close()
    assert len(dispatcher.receipts) == SinkDispatcher.RECEIPTS_KEPT
    assert dispatcher.receipts[-1][2].startswith("error")
