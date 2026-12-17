"""Shipped console assets must not take their Content-Type from the OS MIME table.

On Windows, ``mimetypes`` reads the registry, where ``.js`` is commonly
registered as ``text/plain``. The dashboard sends
``X-Content-Type-Options: nosniff``, so a browser then refuses to execute
``app.js`` and the console never leaves its connecting state. The asset set
is fixed and known, so its types are declared in the handler instead.
"""

from functools import partial
from http.server import ThreadingHTTPServer
import threading
from urllib.request import urlopen

from bruhos.dashboard import Handler


def test_shipped_assets_ignore_the_os_mime_table(tmp_path, monkeypatch):
    # Simulate a host whose MIME table calls everything text/plain (the
    # Windows-registry .js case); the shipped assets must not inherit it.
    monkeypatch.setattr(
        'bruhos.dashboard.mimetypes.guess_type',
        lambda path: ('text/plain', None),
    )
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, root=tmp_path))
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    url = f'http://127.0.0.1:{server.server_port}'
    try:
        for path, kind in {
            '/': 'text/html',
            '/index.html': 'text/html',
            '/app.js': 'text/javascript',
            '/styles.css': 'text/css',
            '/assets/favicon.png': 'image/png',
            '/assets/bruh.webp': 'image/webp',
            '/assets/NOTICE.md': 'text/markdown',
        }.items():
            with urlopen(url + path) as response:
                assert response.status == 200
                assert response.headers['Content-Type'] == kind
                assert response.headers['X-Content-Type-Options'] == 'nosniff'
        with urlopen(url + '/status') as response:
            assert response.headers['Content-Type'] == 'application/json'
    finally:
        server.shutdown()
        server.server_close()
        worker.join(2)
