from functools import partial
from http.server import ThreadingHTTPServer
import json
import socket
import threading
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from bruhos.dashboard import Handler, _valid_loopback_host, status_data
from bruhos.runtime import Runtime
from bruhos.brain import make_planner
from bruhos.sim.kinematic import SimBody
from bruhos.trace import TraceWriter


def test_saved_runtime_trace_and_corrupt_neighbor(tmp_path):
    ep = Runtime(SimBody(), make_planner('rules')).run('Wave hello.')
    TraceWriter(tmp_path).write(ep)
    broken = tmp_path/'broken'
    broken.mkdir()
    (broken/'episode.json').write_text('{}')
    data = status_data(tmp_path)
    assert len(data['episodes']) == 1
    assert data['episodes'][0]['episode_id'] == ep.episode_id
    assert data['episodes'][0]['verified']
    assert data['skipped'] == 1
    steps = tmp_path/ep.episode_id/'steps.jsonl'
    records = steps.read_text().splitlines()
    record = json.loads(records[0]);record['outcome']['detail'] = 'changed'
    records[0] = json.dumps(record)
    steps.write_text('\n'.join(records)+'\n')
    assert not status_data(tmp_path)['episodes'][0]['verified']


def test_empty_root_and_http_asset_boundary(tmp_path):
    assert status_data(tmp_path)['episodes'] == []
    (tmp_path/'secret.txt').write_text('private')
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, root=tmp_path))
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    url = f'http://127.0.0.1:{server.server_port}'
    try:
        for path in ('/', '/app.js', '/styles.css', '/assets/favicon.png'):
            with urlopen(url+path) as response:
                assert response.status == 200
                assert response.headers['X-Content-Type-Options'] == 'nosniff'
        with urlopen(url+'/status') as response:
            assert json.load(response)['episodes'] == []
        for path in ('/secret.txt', '/../secret.txt', '/camera.jpg'):
            with pytest.raises(HTTPError) as err:
                urlopen(url+path)
            assert err.value.code == 404
    finally:
        server.shutdown();server.server_close();worker.join(2)


def test_latest_twelve_are_sorted_and_external_links_skipped(tmp_path):
    ep = Runtime(SimBody(), make_planner('rules')).run('Wave hello.')
    for index in range(14):
        ep.episode_id = f'episode-{index}'
        ep.started_at = index
        TraceWriter(tmp_path).write(ep)
    (tmp_path/'linked').symlink_to(tmp_path/'episode-0', target_is_directory=True)
    from bruhos.dashboard import load_episode
    with patch('bruhos.dashboard.load_episode', wraps=load_episode) as loader:
        data = status_data(tmp_path)
    assert loader.call_count == 12
    assert all('plan' not in e for e in data['episodes'])
    assert [e['started_at'] for e in data['episodes']] == list(range(13, 1, -1))
    assert data['skipped'] == 1


@pytest.mark.parametrize('timestamp', [True, float('nan'), float('inf'), 10**400])
def test_invalid_timestamp_does_not_break_status_json(tmp_path, timestamp):
    ep = Runtime(SimBody(), make_planner('rules')).run('Wave hello.')
    ep.started_at = timestamp
    TraceWriter(tmp_path).write(ep)
    data = status_data(tmp_path)
    assert data['episodes'] == []
    assert data['skipped'] == 1
    json.dumps(data, allow_nan=False)


def test_valid_loopback_host_rejects_spoofed_and_malformed_values():
    for valid in (
        ['127.0.0.1'],
        ['127.0.0.1:8765'],
        ['127.0.0.1:8765 '],
        ['localhost'],
        ['localhost\t'],
        ['LOCALHOST:8765'],
        ['[::1]'],
        ['[::1]:8765'],
    ):
        assert _valid_loopback_host(valid), valid

    for invalid in (
        None,
        [],
        [''],
        [' \t '],
        ['evil.example:8765'],
        ['evil.example@127.0.0.1:8765'],
        ['user:pass@localhost:8765'],
        ['127.0.0.1/evil'],
        ['127.0.0.1?evil=1'],
        ['127.0.0.1#evil'],
        ['127.0.0.1\\evil'],
        ['127.0.0.1:'],
        ['127.0.0.1:0'],
        ['127.0.0.1:abc'],
        ['127.0.0.1:99999'],
        ['127.0.0.1 8765'],
        ['[::1'],
        ['127.0.0.1:8765', 'evil.example'],
    ):
        assert not _valid_loopback_host(invalid), invalid


def _raw_get_status(port: int, host_lines: list[str]) -> int:
    req = 'GET /status HTTP/1.1\r\n' + ''.join(f'{h}\r\n' for h in host_lines) + 'Connection: close\r\n\r\n'
    with socket.create_connection(('127.0.0.1', port), timeout=2) as sock:
        sock.sendall(req.encode('ascii'))
        head = b''
        while b'\r\n' not in head:
            chunk = sock.recv(4096)
            if not chunk:
                break
            head += chunk
    return int(head.split(b'\r\n', 1)[0].split()[1])


def test_http_host_header_rejects_spoofed_malformed_and_duplicate_hosts(tmp_path):
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, root=tmp_path))
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        port = server.server_port
        assert _raw_get_status(port, [f'Host: 127.0.0.1:{port}']) == 200
        assert _raw_get_status(port, [f'Host: 127.0.0.1:{port} \t']) == 200
        assert _raw_get_status(port, [f'Host: localhost:{port}']) == 200
        assert _raw_get_status(port, [f'Host: [::1]:{port}']) == 200
        for bad_headers in (
            [],
            [f'Host: evil.example@127.0.0.1:{port}'],
            ['Host: 127.0.0.1/evil'],
            ['Host: 127.0.0.1:0'],
            ['Host: 127.0.0.1:abc'],
            ['Host: [::1'],
            [f'Host: 127.0.0.1:{port}', 'Host: evil.example'],
        ):
            assert _raw_get_status(port, bad_headers) == 421, bad_headers
    finally:
        server.shutdown(); server.server_close(); worker.join(2)
