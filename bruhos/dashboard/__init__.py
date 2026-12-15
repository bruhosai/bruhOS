"""Local, read-only console for saved bruhOS episodes."""
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import math
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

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


RESULT_FILTERS = ('all', 'completed', 'other')


def status_data(root, result_filter='all'):
    if result_filter not in RESULT_FILTERS:
        raise ValueError(f'Unknown episode filter: {result_filter!r}')
    candidates, episodes, recent = [], [], []
    skipped = 0
    # Sort small headers first; read/hash step histories only for the visible
    # pages: the latest twelve overall (headline counts) and, when a result
    # filter is selected, the latest twelve matching it. Filtering must happen
    # before the twelve-episode cap, or a matching episode just outside the
    # latest twelve is reported as "no episodes match this filter".
    for path in Path(root).glob('*/episode.json'):
        try:
            if path.parent.is_symlink() or path.is_symlink() or (path.parent / 'steps.jsonl').is_symlink():
                raise ValueError('Linked trace')
            header = json.loads(path.read_text())
            started = header['started_at']
            if type(started) not in (int, float) or not math.isfinite(started):
                raise ValueError('Invalid episode timestamp')
            json.dumps(header, allow_nan=False)
            candidates.append((started, path.parent, bool(header['success'])))
        except TRACE_ERRORS:
            skipped += 1
    for _, directory, success in sorted(candidates, key=lambda item: item[0], reverse=True):
        matches = result_filter == 'all' or success == (result_filter == 'completed')
        want_recent = len(recent) < 12
        want_episode = matches and len(episodes) < 12
        if not (want_recent or want_episode):
            if len(recent) == 12 and len(episodes) == 12:
                break
            continue
        try:
            episode = load_episode(directory)
            header = episode.header()
            json.dumps(header, allow_nan=False)
            summary = {key: header[key] for key in SUMMARY_FIELDS}
            summary = dict(summary, verified=verify_episode(episode))
        except TRACE_ERRORS:
            # Concurrent/incomplete records do not hide other readable episodes.
            skipped += 1
            continue
        if want_recent:
            recent.append(summary)
        if want_episode:
            episodes.append(summary)
        if len(recent) == 12 and len(episodes) == 12:
            break
    return {
        'version': __version__, 'episodes': episodes, 'skipped': skipped,
        'recent_total': len(recent),
        'recent_verified': sum(1 for ep in recent if ep['verified']),
    }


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
        if path == '/status':
            result_filter = parse_qs(urlsplit(self.path).query).get('filter', ['all'])[0]
            if result_filter not in RESULT_FILTERS:
                self.send_error(400)
                return
            data = json.dumps(status_data(self.root, result_filter)).encode()
            kind = 'application/json'
        else:
            if path not in PUBLIC:
                self.send_error(404)
                return
            data = PUBLIC[path].read_bytes()
            kind = mimetypes.guess_type(str(PUBLIC[path]))[0] or 'application/octet-stream'
        self.send_response(200)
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
