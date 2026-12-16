import pytest

from bruhos.schemas import Episode
from bruhos.trace.sinks import Sink, SinkDispatcher


class _RecordingSink(Sink):
    name = "recording"

    def emit(self, ep):
        return {"episode_id": ep.episode_id}


def _episode():
    return Episode(episode_id="ep-1", instruction="wave", brain="rules", body="sim", started_at=0.0)


def test_flush_after_close_returns_once_the_queue_has_drained():
    dispatcher = SinkDispatcher([_RecordingSink()])
    dispatcher.submit(_episode())
    dispatcher.close()
    assert dispatcher.flush(timeout=5) is True
    assert dispatcher.receipts == [("ep-1", "recording", {"episode_id": "ep-1"})]


def test_close_is_idempotent_and_submit_after_close_is_refused():
    dispatcher = SinkDispatcher([])
    dispatcher.close()
    dispatcher.close()
    assert dispatcher.flush(timeout=5) is True
    with pytest.raises(RuntimeError, match="closed"):
        dispatcher.submit(_episode())
