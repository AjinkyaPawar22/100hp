"""100 HP website security health check - web server.

Run:  py app.py
Open: http://127.0.0.1:8000

Only safe, public checks are done. This is not a full VAPT scanner.
"""

import os
import threading
import time
import traceback
import urllib.parse
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from healthcheck.i18n import LANGUAGES, text
from healthcheck.network import ScanError
from healthcheck.report import scan
from healthcheck.views import STATIC, STATIC_FILES, render_page

SECURITY_HEADERS = {
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Content-Security-Policy": (
        "default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; "
        "form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
    ),
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


class RateLimiter:
    """Sliding window per visitor. In memory, so each server instance counts alone."""

    def __init__(self, limit=10, window=60):
        self.limit, self.window = limit, window
        self.visits = {}
        self.lock = threading.Lock()

    def allow(self, visitor):
        now = time.monotonic()
        with self.lock:
            for key in [k for k, times in self.visits.items() if times[-1] <= now - self.window]:
                del self.visits[key]
            times = self.visits.setdefault(visitor, deque())
            while times and times[0] <= now - self.window:
                times.popleft()
            if len(times) >= self.limit:
                return False
            times.append(now)
            return True


class ReportCache:
    """Keep recent reports briefly, so switching language does not scan again."""

    def __init__(self, seconds=60, size=200):
        self.seconds, self.size = seconds, size
        self.items = {}
        self.lock = threading.Lock()

    def get(self, key):
        with self.lock:
            saved_at, report = self.items.get(key, (0, None))
            return report if report and time.monotonic() - saved_at < self.seconds else None

    def put(self, key, report):
        with self.lock:
            self.items.pop(key, None)
            while len(self.items) >= self.size:
                del self.items[next(iter(self.items))]
            self.items[key] = (time.monotonic(), report)


rate_limiter = RateLimiter()
report_cache = ReportCache()


class Handler(BaseHTTPRequestHandler):
    def visitor(self):
        # Vercel sets x-real-ip itself. Elsewhere a visitor could fake it.
        if os.environ.get("VERCEL"):
            return self.headers.get("x-real-ip") or self.client_address[0]
        return self.client_address[0]

    def respond(self, status, body, content_type="text/html; charset=utf-8", extra=None):
        body = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        headers = {"Content-Type": content_type, "Content-Length": str(len(body)),
                   "Cache-Control": "no-store", **SECURITY_HEADERS, **(extra or {})}
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        parts = urllib.parse.urlsplit(self.path)
        if parts.path.startswith("/static/"):
            self.serve_static(parts.path.removeprefix("/static/"), versioned=bool(parts.query))
        elif parts.path == "/":
            self.serve_page(urllib.parse.parse_qs(parts.query))
        else:
            self.respond(404, "Not found", "text/plain; charset=utf-8")

    do_HEAD = do_GET

    def serve_static(self, name, versioned):
        if name not in STATIC_FILES:
            self.respond(404, "Not found", "text/plain; charset=utf-8")
            return
        # The page links to ?v=<content hash>, so those can be cached for long.
        cache = "public, max-age=31536000, immutable" if versioned else "public, max-age=3600"
        self.respond(200, STATIC[name], STATIC_FILES[name], {"Cache-Control": cache})

    def serve_page(self, query):
        lang = query.get("lang", ["en"])[0]
        lang = lang if lang in LANGUAGES else "en"
        url = query.get("url", [""])[0].strip()
        if not url or self.command == "HEAD":  # link previews must not start scans
            self.respond(200, render_page(lang, url))
            return

        # "Check again" sends fresh=1, so a fix shows up straight away.
        report = None if "fresh" in query else report_cache.get(url)
        if report is None:
            if not rate_limiter.allow(self.visitor()):
                self.respond(429, render_page(lang, url, error=text("error_rate", lang)),
                             extra={"Retry-After": str(rate_limiter.window)})
                return
            try:
                report = scan(url)
            except ScanError as error:
                self.respond(400, render_page(lang, url, error=text(error.key, lang)))
                return
            except Exception:
                traceback.print_exc()
                self.respond(500, render_page(lang, url, error=text("error_internal", lang)))
                return
            report_cache.put(url, report)
        self.respond(200, render_page(lang, url, report))

    def log_message(self, format, *args):
        pass


# Vercel Python runtime entrypoint alias.
handler = Handler

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"
    print(f"Open http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
