import http.client
import re
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest import mock
from urllib.parse import urlencode

import app
from healthcheck.network import HostNotFound
from tests.test_checks import report


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        for name, value in (("rate_limiter", app.RateLimiter()), ("report_cache", app.ReportCache())):
            patcher = mock.patch.object(app, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def request(self, path="/", method="GET", **query):
        connection = http.client.HTTPConnection(*self.server.server_address, timeout=10)
        self.addCleanup(connection.close)
        connection.request(method, path + ("?" + urlencode(query) if query else ""))
        response = connection.getresponse()
        return response, response.read().decode("utf-8")

    def test_landing_in_both_languages(self):
        for lang, title in (("en", "How much HP"), ("ja", "残りHPは"), ("xx", "How much HP")):
            response, body = self.request(lang=lang)
            self.assertEqual(response.status, 200)
            self.assertIn(title, body)
            self.assertNotIn("{{", body)
            self.assertIn("100 HP", body)

    def test_reports_render(self):
        reports = [report(), report(pairs=(), spf=(), dmarc=()), report(domain=None),
                   report(cert_error="expired"), report(scheme="http", redirects=False)]
        for index, item in enumerate(reports):
            for lang in ("en", "ja"):
                with self.subTest(index=index, lang=lang), mock.patch.object(app, "scan", return_value=item):
                    response, body = self.request(url=f"site{index}.com", lang=lang)
                    self.assertEqual(response.status, 200)
                    self.assertEqual(len(re.findall(r'id="check-\w+"', body)) - 2, 11)
                    self.assertIn(f'class="bar-value" width="{item.score}"', body)
                    self.assertNotRegex(body, r"\{(domain|days|value|points)\}|\{\{")
                    self.assertNotIn(" style=", body)  # blocked by our own CSP

    def test_problems_come_first_and_passes_are_folded(self):
        with mock.patch.object(app, "scan", return_value=report(redirects=False, dmarc=())):
            _, body = self.request(url="a.com")
        self.assertLess(body.index('id="check-dmarc"'), body.index('id="check-https"'))
        self.assertLess(body.index('id="check-https"'), body.index('<details class="folded'))
        self.assertIn("1. Fake email protection (DMARC) (Email / DNS admin)", body)
        with mock.patch.object(app, "scan", return_value=report()):
            _, body = self.request(url="b.com")
        self.assertIn('<details class="folded card" open>', body)
        self.assertNotIn("data-copy-from", body)

    def test_theme_loads_before_the_styles(self):
        _, body = self.request()
        self.assertLess(body.index("/static/theme.js"), body.index("/static/styles.css"))
        self.assertIn("data-theme-switch", body)

    def test_input_is_escaped(self):
        _, body = self.request(url='"><script>alert(1)</script>{{FOOTER}}')
        self.assertNotIn("<script>alert", body)
        self.assertIn("{{FOOTER}}", body)

    def test_errors_are_specific(self):
        with mock.patch.object(app, "scan", side_effect=HostNotFound):
            response, body = self.request(url="missing.example")
        self.assertEqual(response.status, 400)
        self.assertIn("could not find that website", body)
        with mock.patch.object(app, "scan", side_effect=RuntimeError), mock.patch("traceback.print_exc"):
            self.assertEqual(self.request(url="a.com")[0].status, 500)

    def test_language_switch_uses_cache(self):
        with mock.patch.object(app, "scan", return_value=report()) as scan:
            self.request(url="example.com", lang="en")
            self.request(url="example.com", lang="ja")
        scan.assert_called_once()

    def test_check_again_skips_the_cache(self):
        with mock.patch.object(app, "scan", return_value=report(dmarc=())) as scan:
            _, body = self.request(url="example.com")
            self.assertIn("url=example.com&amp;fresh=1", body)
            self.request(url="example.com", fresh="1")
        self.assertEqual(scan.call_count, 2)

    def test_rate_limit(self):
        with mock.patch.object(app, "scan", return_value=report()):
            statuses = [self.request(url=f"site{i}.com")[0].status for i in range(11)]
        self.assertEqual(statuses, [200] * 10 + [429])

    def test_head_does_not_scan(self):
        with mock.patch.object(app, "scan") as scan:
            response, body = self.request(method="HEAD", url="example.com")
        self.assertEqual((response.status, body), (200, ""))
        scan.assert_not_called()

    def test_static_and_404(self):
        self.assertEqual(self.request("/static/styles.css")[0].status, 200)
        for path in ("/static/../app.py", "/static/nope.js", "/nope"):
            self.assertEqual(self.request(path)[0].status, 404)

    def test_own_security_headers(self):
        response, _ = self.request()
        for name in app.SECURITY_HEADERS:
            self.assertIsNotNone(response.getheader(name))
