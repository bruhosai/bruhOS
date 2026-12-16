from functools import partial
import socket
import threading
from unittest.mock import patch
from urllib.request import urlopen

from bruhos.dashboard import Handler, _Server


def test_dashboard_listens_without_reverse_dns(tmp_path):
    # A stalled resolver must not delay listen(): the console binds
    # 127.0.0.1 only and never reads server_name.
    with patch.object(socket, 'getfqdn', side_effect=AssertionError('reverse DNS lookup')):
        server = _Server(('127.0.0.1', 0), partial(Handler, root=tmp_path))
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        assert server.server_name == '127.0.0.1'
        assert server.server_port > 0
        with urlopen(f'http://127.0.0.1:{server.server_port}/status') as response:
            assert response.status == 200
    finally:
        server.shutdown()
        server.server_close()
