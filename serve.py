#!/usr/bin/env python3
"""Serve the Trsee prototypes and docs on this computer.

Run it (or double-click one of the "Open Trsee" launchers) and your browser
opens the hub page. Uses only the Python 3 standard library.

    python3 serve.py              # start on port 8000, or the next free one
    python3 serve.py --port 9000  # start looking from another port
    python3 serve.py --no-browser # don't open a browser window
"""

import argparse
import http.server
import os
import posixpath
import sys
import threading
import urllib.parse
import webbrowser

ROOT = os.path.dirname(os.path.realpath(__file__))
HUB = "index.html"

# Some folders are symlinks (prototypes/*/shared -> ../shared and similar).
# Windows checkouts and ZIPs unpacked on Windows often turn a symlink into a
# tiny text file that holds the link target, e.g. "../shared". We follow those.
LINK_FILE_MAX_BYTES = 512

MIME = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".json": "application/json",
    ".geojson": "application/geo+json",
    ".pdf": "application/pdf",
    ".md": "text/plain; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
}


def inside_root(path):
    root = os.path.normcase(ROOT)
    path = os.path.normcase(os.path.realpath(path))
    return path == root or path.startswith(root + os.sep)


def link_file_target(path):
    """If `path` is a text file standing in for a symlink, return its target."""
    try:
        if not os.path.isfile(path) or os.path.getsize(path) > LINK_FILE_MAX_BYTES:
            return None
        with open(path, "rb") as f:
            raw = f.read()
        text = raw.decode("utf-8").strip()
    except (OSError, UnicodeDecodeError):
        return None
    if not text or "\n" in text or "\0" in text or os.path.isabs(text):
        return None
    target = os.path.normpath(os.path.join(os.path.dirname(path), *text.split("/")))
    if os.path.exists(target) and inside_root(target):
        return target
    return None


def resolve(url_path):
    """Map a URL path to a file under ROOT, following symlinks and link files."""
    current = ROOT
    parts = [p for p in posixpath.normpath(url_path).split("/") if p not in ("", ".", "..")]
    for part in parts:
        if os.path.dirname(part) or part in (os.curdir, os.pardir):
            return None
        current = os.path.join(current, part)
        if not os.path.exists(current):
            return None
        if os.path.isfile(current):
            target = link_file_target(current)
            if target:
                current = target
    return current if inside_root(current) else None


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **MIME)

    def translate_path(self, path):
        path = urllib.parse.unquote(path.split("?", 1)[0].split("#", 1)[0])
        resolved = resolve(path)
        if resolved is None:
            return os.path.join(ROOT, "__not_found__")
        if path.endswith("/") and os.path.isdir(resolved):
            resolved = os.path.join(resolved, "")
        return resolved

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass

    def log_error(self, fmt, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False


def find_server(start_port):
    for port in range(start_port, start_port + 50):
        try:
            return Server(("127.0.0.1", port), Handler), port
        except OSError:
            continue
    sys.exit("Could not find a free port between %d and %d." % (start_port, start_port + 49))


def main():
    parser = argparse.ArgumentParser(description="Serve the Trsee prototypes and docs locally.")
    parser.add_argument("--port", type=int, default=8000, help="first port to try (default 8000)")
    parser.add_argument("--no-browser", action="store_true", help="don't open a browser window")
    args = parser.parse_args()

    server, port = find_server(args.port)
    url = "http://127.0.0.1:%d/%s" % (port, HUB)
    print()
    print("  Trsee is running at  %s" % url)
    print()
    print("  Keep this window open while you look around.")
    print("  To stop, press Ctrl+C (or just close this window).")
    print()
    sys.stdout.flush()

    if not args.no_browser:
        threading.Timer(0.6, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
