import json
import socket
import ssl
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

from healthcheck import network
from healthcheck.network import (
    BlockedHost, HostNotFound, InvalidURL, Target, Unreachable, fetch, fetch_site, parse_url,
)


def dns(*addresses):
    return mock.patch("socket.getaddrinfo", return_value=[
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", (a, 0)) for a in addresses
    ])


class ParseUrl(unittest.TestCase):
    def test_valid(self):
        cases = {
            "example.com": "https://example.com/",
            " HTTP://Example.com:80/a b?q=1 ": "http://example.com/a%20b?q=1",
            "https://example.com/日本": "https://example.com/%E6%97%A5%E6%9C%AC",
            "日本.jp": "https://xn--wgv71a.jp/",
            "https://example.com/a%20b": "https://example.com/a%20b",
        }
        for raw, expected in cases.items():
            with self.subTest(raw):
                self.assertEqual(parse_url(raw).url, expected)

    def test_invalid(self):
        for raw in ("", "ftp://example.com", "http://example.com:22", "https://user:pw@example.com",
                    "javascript:alert(1)", "https://", "http://[::1]/", "hello world", "a" * 3000):
            with self.subTest(raw[:30]), self.assertRaises(InvalidURL):
                parse_url(raw)


class PublicHosts(unittest.TestCase):
    def test_blocked(self):
        for address in ("127.0.0.1", "10.0.0.1", "169.254.169.254", "192.168.1.1", "0.0.0.0",
                        "224.0.0.1", "::1", "fd00::1", "::ffff:127.0.0.1", "64:ff9b::7f00:1"):
            with self.subTest(address), dns("93.184.215.14", address), self.assertRaises(BlockedHost):
                network.resolve_public("example.com")

    def test_not_found(self):
        for error in (socket.gaierror, OSError(16, "Device or resource busy")):
            with self.subTest(error), mock.patch("socket.getaddrinfo", side_effect=error):
                with self.assertRaises(HostNotFound):
                    network.resolve_public("missing.example")

    def test_connects_to_the_checked_address(self):
        with dns("93.184.215.14") as lookup, mock.patch("socket.create_connection") as connect:
            network.open_socket("example.com", 80, network.time.monotonic() + 5)
        lookup.assert_called_once()
        self.assertEqual(connect.call_args.args[0], ("93.184.215.14", 80))


    def test_retries_a_lost_connection(self):
        with dns("93.184.215.14"), mock.patch(
                "socket.create_connection", side_effect=[TimeoutError, "socket"]) as connect:
            sock = network.open_socket("example.com", 443, network.time.monotonic() + 5)
        self.assertEqual((sock, connect.call_count), ("socket", 2))


class LocalSite(BaseHTTPRequestHandler):
    def do_GET(self):
        location = {
            "/hop": "/final", "/loop": "/loop", "/secure": "https://example.com/",
            "/port": "http://example.com:22/",
        }.get(self.path)
        self.send_response(302 if location else 404)
        if location:
            self.send_header("Location", location)
        self.send_header("X-Test", "yes")
        self.end_headers()

    def log_message(self, *args):
        pass


class Fetching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), LocalSite)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        def connect(host, port, deadline):
            return socket.create_connection(self.server.server_address, 5)
        patcher = mock.patch.object(network, "open_socket", side_effect=connect)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_follows_redirects_and_reads_error_pages(self):
        page = fetch(Target("http", "example.com", "/hop"))
        self.assertEqual((page.target.path, page.headers["X-Test"]), ("/final", "yes"))

    def test_bad_redirects(self):
        for path in ("/loop", "/port"):
            with self.subTest(path), self.assertRaises(Unreachable):
                fetch(Target("http", "example.com", path))

    def test_stops_at_https(self):
        page = fetch(Target("http", "example.com", "/secure"), stop_at_https=True)
        self.assertEqual(page.target.scheme, "https")

    def test_falls_back_to_http(self):
        # The local server does not speak TLS, so HTTPS fails first.
        self.assertEqual(fetch_site(Target("https", "example.com")).target.scheme, "http")


class TimeLimits(unittest.TestCase):
    def test_slowest_scan_fits_the_vercel_limit(self):
        config = json.loads((Path(__file__).parent.parent / "vercel.json").read_text())
        slowest = (network.HTTPS_BUDGET + network.HTTP_FALLBACK_BUDGET
                   + network.DNS_TIMEOUT * len(network.DNS_PROVIDERS))
        self.assertLess(slowest, config["functions"]["app.py"]["maxDuration"])

    def test_silent_server_stops_at_the_budget(self):
        with socket.create_server(("127.0.0.1", 0)) as server:
            def connect(host, port, deadline):
                return socket.create_connection(server.getsockname(), 5)
            started = network.time.monotonic()
            for scheme in ("http", "https"):
                with mock.patch.object(network, "open_socket", side_effect=connect):
                    with self.assertRaises(Unreachable):
                        fetch(Target(scheme, "example.com"), budget=0.3)
        self.assertLess(network.time.monotonic() - started, 2)


class Certificates(unittest.TestCase):
    def test_bad_certificate_survives_a_timeout(self):
        def fetch_after(code):
            error = ssl.SSLCertVerificationError()
            error.verify_code = code
            with mock.patch.object(network, "_request_once", side_effect=[error, TimeoutError]):
                return fetch(Target("https", "example.com"))
        page = fetch_after(10)
        self.assertEqual((page.cert_error, page.headers), ("expired", None))
        with self.assertRaises(Unreachable):
            fetch_after(20)

    def test_bad_certificate_is_reported_not_raised(self):
        for code, reason in ((10, "expired"), (62, "wrong_host"), (20, "unverified")):
            error = ssl.SSLCertVerificationError()
            error.verify_code = code
            replies = [error, (200, {}, None)]
            with self.subTest(code), mock.patch.object(network, "_request_once", side_effect=replies):
                self.assertEqual(fetch(Target("https", "example.com")).cert_error, reason)
