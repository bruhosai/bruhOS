"""Local, read-only console for saved bruhOS episodes."""
from collections import OrderedDict
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import math
import os
from pathlib import Path
import stat
import threading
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

# The console polls /status every 2 seconds and traces are never rotated, so
# re-reading every header and re-hashing the visible episodes on each poll
# makes the console slower the longer the robot runs. Cache both stages,
# keyed by the identity of the two trace files: any rewrite (including one
# that restores mtime, which still moves ctime) changes the key and is
# re-read and re-verified on the next poll.
_CACHE_LIMIT = 1024
_MISS = object()
_header_cache = OrderedDict()   # trace key -> started_at, or None if unreadable
_episode_cache = OrderedDict()  # trace key -> summary dict, or None if unreadable
_cache_lock = threading.Lock()


def _stat_key(path):
    """Identity of one trace file, or None when it cannot be stat'ed."""
    try:
        st = os.lstat(path)
    except OSError:
        return None
    return (st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_mode)


def _cache_get(cache, key):
    with _cache_lock:
        if key not in cache:
            return _MISS
        cache.move_to_end(key)
        return cache[key]


def _cache_put(cache, key, value):
    with _cache_lock:
        cache[key] = value
        cache.move_to_end(key)
        while len(cache) > _CACHE_LIMIT:
            cache.popitem(last=False)


def status_data(root):
    candidates, episodes = [], []
    skipped = 0
    # Sort small headers first; read/hash step histories only for the visible page.
    try:
        entries = list(os.scandir(root))
    except OSError:
        entries = []
    for entry in entries:
        directory = entry.path
        header_path = os.path.join(directory, 'episode.json')
        steps_path = os.path.join(directory, 'steps.jsonl')
        try:
            header_stat = os.lstat(header_path)
        except OSError:
            continue  # not an episode directory
        steps_key = _stat_key(steps_path)
        try:
            linked_directory = entry.is_symlink()
        except OSError:
            linked_directory = False
        if (linked_directory or stat.S_ISLNK(header_stat.st_mode)
                or (steps_key is not None and stat.S_ISLNK(steps_key[4]))):
            skipped += 1
            continue
        key = (directory,
               (header_stat.st_ino, header_stat.st_size, header_stat.st_mtime_ns,
                header_stat.st_ctime_ns, header_stat.st_mode),
               steps_key)
        started = _cache_get(_header_cache, key)
        if started is _MISS:
            try:
                with open(header_path) as f:
                    header = json.load(f)
                started = header['started_at']
                if type(started) not in (int, float) or not math.isfinite(started):
                    raise ValueError('Invalid episode timestamp')
                json.dumps(header, allow_nan=False)
            except TRACE_ERRORS:
                started = None
            if _stat_key(header_path) == key[1] and _stat_key(steps_path) == key[2]:
                _cache_put(_header_cache, key, started)
        if started is None:
            skipped += 1
        else:
            candidates.append((started, directory, key))
    for _, directory, key in sorted(candidates, key=lambda item: item[0], reverse=True):
        summary = _cache_get(_episode_cache, key)
        if summary is _MISS:
            try:
                episode = load_episode(directory)
                header = episode.header()
                json.dumps(header, allow_nan=False)
                summary = {field: header[field] for field in SUMMARY_FIELDS}
                summary['verified'] = verify_episode(episode)
            except TRACE_ERRORS:
                # Concurrent/incomplete records do not hide other readable episodes.
                summary = None
            if (_stat_key(os.path.join(directory, 'episode.json')) == key[1]
                    and _stat_key(os.path.join(directory, 'steps.jsonl')) == key[2]):
                _cache_put(_episode_cache, key, summary)
        if summary is None:
            skipped += 1
            continue
        episodes.append(dict(summary))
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
        if path == '/status':
            data, kind = json.dumps(status_data(self.root)).encode(), 'application/json'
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
