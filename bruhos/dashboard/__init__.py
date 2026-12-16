"""Local, read-only console for saved bruhOS episodes."""
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import math
from pathlib import Path
from urllib.parse import urlsplit

from bruhos import __version__
from bruhos._net import is_loopback
from bruhos.trace import load_episode, verify_episode

WEB = Path(__file__).with_name('web')
PUBLIC = {'/': WEB / 'index.html'} | {
    '/' + p.relative_to(WEB).as_posix(): p
    for p in WEB.rglob('*') if p.is_file()
}
SUMMARY_FIELDS = (
    'episode_id', 'instruction', 'body', 'brain', 'started_at', 'success',
    'end_reason', 'recoveries', 'trace_root', 'n_steps',
)
TRACE_ERRORS = (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError)


def parse_range(header, size):
    """Single byte range as (start, end) inclusive, 'unsatisfiable', or None to ignore.

    Invalid syntax, unknown units and multi-range requests are ignored (full
    200), as RFC 9110 allows; only a well-formed range that starts past the
    end of the file is unsatisfiable.
    """
    if not header or ',' in header:
        return None
    unit, sep, spec = header.replace(' ', '').partition('=')
    first, dash, last = spec.partition('-')
    if unit.lower() != 'bytes' or not sep or not dash:
        return None
    if not all(part == '' or (part.isascii() and part.isdigit()) for part in (first, last)):
        return None
    if first == '' and last == '':
        return None

    def number(part):  # cap absurd digit counts instead of tripping int()'s limit
        return int(part) if len(part) <= 18 else 10 ** 18
    if first == '':  # suffix range: last N bytes
        suffix = number(last)
        if suffix == 0:
            return None
        if size == 0:
            return 'unsatisfiable'
        return (max(0, size - suffix), size - 1)
    start = number(first)
    if last != '' and number(last) < start:
        return None
    if start >= size:
        return 'unsatisfiable'
    return (start, size - 1 if last == '' else min(number(last), size - 1))


def status_data(root):
    candidates, episodes = [], []
    skipped = 0
    # Sort small headers first; read/hash step histories only for the visible page.
    for path in Path(root).glob('*/episode.json'):
        try:
            if path.parent.is_symlink() or path.is_symlink() or (path.parent / 'steps.jsonl').is_symlink():
                raise ValueError('Linked trace')
            header = json.loads(path.read_text())
            started = header['started_at']
            if type(started) not in (int, float) or not math.isfinite(started):
                raise ValueError('Invalid episode timestamp')
            json.dumps(header, allow_nan=False)
            candidates.append((started, path.parent))
        except TRACE_ERRORS:
            skipped += 1
    for _, directory in sorted(candidates, key=lambda item: item[0], reverse=True):
        try:
            episode = load_episode(directory)
            header = episode.header()
            json.dumps(header, allow_nan=False)
            summary = {key: header[key] for key in SUMMARY_FIELDS}
            episodes.append(dict(summary, verified=verify_episode(episode)))
        except TRACE_ERRORS:
            # Concurrent/incomplete records do not hide other readable episodes.
            skipped += 1
            continue
        if len(episodes) == 12:
            break
    return {'version': __version__, 'episodes': episodes, 'skipped': skipped}


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, root, **kwargs):
        self.root = root
        super().__init__(*args, **kwargs)

    def do_GET(self):
        # A page on another site can rebind its hostname to 127.0.0.1; only answer to loopback names.
        if not is_loopback(urlsplit('//' + (self.headers.get('Host') or '')).hostname):
            self.send_error(421)
            return
        path = urlsplit(self.path).path
        status, extra = 200, []
        if path == '/status':
            data, kind = json.dumps(status_data(self.root)).encode(), 'application/json'
        else:
            if path not in PUBLIC:
                self.send_error(404)
                return
            data = PUBLIC[path].read_bytes()
            kind = mimetypes.guess_type(str(PUBLIC[path]))[0] or 'application/octet-stream'
            extra.append(('Accept-Ranges', 'bytes'))
            # No validator is issued, so an If-Range can never match: send the full file.
            size = len(data)
            byte_range = None if self.headers.get('If-Range') else parse_range(
                self.headers.get('Range'), size)
            if byte_range == 'unsatisfiable':
                status, data = 416, b''
                extra.append(('Content-Range', f'bytes */{size}'))
            elif byte_range is not None:
                start, end = byte_range
                status, data = 206, data[start:end + 1]
                extra.append(('Content-Range', f'bytes {start}-{end}/{size}'))
        self.send_response(status)
        for name, value in extra:
            self.send_header(name, value)
        self.send_header('Content-Type', kind)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def serve(root='traces', port=8765):
    with ThreadingHTTPServer(('127.0.0.1', port), partial(Handler, root=Path(root))) as server:
        print(f'bruhOS trace console: http://127.0.0.1:{server.server_port}/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
