"""SinkDispatcher must refuse a sink list that can only drop traces or kill its worker."""

from __future__ import annotations

import pytest

from bruhos.schemas import Episode
from bruhos.trace import SinkDispatcher


def _ep(episode_id: str) -> Episode:
    return Episode(episode_id=episode_id, instruction="Wave hello.", brain="rules",
                   body="sim", started_at=0.0)


class _Good:
    name = "good"

    def emit(self, ep):
        return {"path": ep.episode_id}


@pytest.mark.parametrize("sinks", [[], (), None, "local", [None], [object()], [_Good(), None]])
def test_unusable_sink_list_is_rejected_at_construction(sinks):
    with pytest.raises(ValueError, match="sink"):
        SinkDispatcher(sinks)


@pytest.mark.parametrize("name,emit", [("", lambda ep: {}), ("  ", lambda ep: {}),
                                       (None, lambda ep: {}), ("x", None), ("x", "emit")])
def test_sink_without_name_or_callable_emit_is_rejected(name, emit):
    sink = type("S", (), {"name": name, "emit": emit})()
    with pytest.raises(ValueError, match="not a usable sink"):
        SinkDispatcher([sink])


def test_good_sink_still_receives_and_flushes():
    d = SinkDispatcher([_Good()])
    d.submit(_ep("e1"))
    assert d.flush(2)
    assert d.receipts == [("e1", "good", {"path": "e1"})]


def test_generator_of_sinks_is_not_exhausted_after_first_episode():
    d = SinkDispatcher(s for s in [_Good()])
    d.submit(_ep("e1"))
    d.submit(_ep("e2"))
    assert d.flush(2)
    assert [r[0] for r in d.receipts] == ["e1", "e2"]
