from functools import partial
from http.server import ThreadingHTTPServer
import json
import threading
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from bruhos.dashboard import Handler, status_data
from bruhos.schemas import Episode
from bruhos.trace import TraceWriter


def write_episode(root, index, success):
    ep = Episode(
        episode_id=f'episode-{index}', instruction='Wave hello.', brain='rules',
        body='sim', started_at=float(index), success=success,
        end_reason='done' if success else 'stopped',
    )
    TraceWriter(root).write(ep)


def test_filter_reaches_past_the_latest_twelve(tmp_path):
    # One failed episode older than twelve completed ones: it is outside the
    # unfiltered page, but the Stopped / failed filter must still find it
    # instead of reporting that no episodes match.
    write_episode(tmp_path, 0, success=False)
    for index in range(1, 13):
        write_episode(tmp_path, index, success=True)

    page = status_data(tmp_path)
    assert [e['episode_id'] for e in page['episodes']] == [
        f'episode-{index}' for index in range(12, 0, -1)
    ]
    assert page['recent_total'] == 12

    failed = status_data(tmp_path, 'other')
    assert [e['episode_id'] for e in failed['episodes']] == ['episode-0']
    assert failed['episodes'][0]['success'] is False
    # Headline counts still describe the latest twelve overall.
    assert failed['recent_total'] == 12
    assert failed['recent_verified'] == page['recent_verified']

    completed = status_data(tmp_path, 'completed')
    assert len(completed['episodes']) == 12
    assert all(e['success'] for e in completed['episodes'])


def test_completed_filter_backfills_from_older_episodes(tmp_path):
    for index in range(3):
        write_episode(tmp_path, index, success=True)
    for index in range(3, 15):
        write_episode(tmp_path, index, success=False)

    completed = status_data(tmp_path, 'completed')
    assert [e['episode_id'] for e in completed['episodes']] == [
        'episode-2', 'episode-1', 'episode-0',
    ]
    assert completed['recent_total'] == 12


def test_unknown_filter_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        status_data(tmp_path, 'bogus')

    write_episode(tmp_path, 0, success=False)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, root=tmp_path))
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    url = f'http://127.0.0.1:{server.server_port}'
    try:
        with urlopen(url + '/status?filter=other') as response:
            data = json.load(response)
        assert [e['episode_id'] for e in data['episodes']] == ['episode-0']
        with urlopen(url + '/status?filter=completed') as response:
            assert json.load(response)['episodes'] == []
        with pytest.raises(HTTPError) as err:
            urlopen(url + '/status?filter=bogus')
        assert err.value.code == 400
    finally:
        server.shutdown(); server.server_close(); worker.join(2)
