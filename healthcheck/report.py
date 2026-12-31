"""Run a scan and turn the results into a language-neutral report."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone

from . import checks, network
from .checks import FAIL, PASS, UNKNOWN, WARN

BAD_CERT_MAX_SCORE = 39  # browsers block the site, so it cannot score above F
GRADES = ((90, "a"), (75, "b"), (60, "c"), (40, "d"), (0, "f"))
TOP_FIXES = 3


@dataclass(frozen=True)
class Report:
    url: str
    results: tuple
    checked_at: datetime
    domain: str | None = None  # main domain used for the email checks

    def get(self, check_id):
        return next(r for r in self.results if r.id == check_id)

    def count(self, *statuses):
        return sum(r.status in statuses for r in self.results)

    @property
    def bad_certificate(self):
        return self.get("tls").status == FAIL and self.get("https").status != FAIL

    @property
    def score(self):
        """Percent of the points we could check. Unknown checks are left out."""
        known = [r for r in self.results if r.status != UNKNOWN]
        possible = sum(r.check.points for r in known)
        score = round(100 * sum(r.earned for r in known) / possible) if possible else 0
        return min(score, BAD_CERT_MAX_SCORE) if self.bad_certificate else score

    def group_score(self, group):
        """Percent for one group of checks, or None if nothing could be checked."""
        known = [r for r in self.results if r.check.group == group and r.status != UNKNOWN]
        possible = sum(r.check.points for r in known)
        return round(100 * sum(r.earned for r in known) / possible) if possible else None

    @property
    def grade(self):
        return next(letter for minimum, letter in GRADES if self.score >= minimum)

    @property
    def risk(self):
        return "low" if self.score >= 85 else "medium" if self.score >= 60 else "high"

    @property
    def issues(self):
        """Problems to fix, most important first."""
        def importance(result):
            return (result.id == "tls" and result.status == FAIL, result.lost)
        found = [r for r in self.results if r.status in (WARN, FAIL)]
        return sorted(found, key=importance, reverse=True)

    @property
    def top_fixes(self):
        return self.issues[:TOP_FIXES]

    @property
    def badges(self):
        def passed(*ids):
            return all(self.get(i).status == PASS for i in ids)
        earned = {
            "https": passed("https") and not self.bad_certificate,
            "headers": passed("hsts", "csp", "frame", "mime", "referrer", "permissions"),
            "cookies": passed("cookies"),
            "tls": passed("tls"),
            "email": passed("spf", "dmarc"),
        }
        return [name for name, ok in earned.items() if ok]


def build_report(page, http_redirects, domain, spf_records, dmarc_records, now=None):
    now = now or datetime.now(timezone.utc)
    headers = page.headers
    is_https = page.target.scheme == "https"
    if headers is None:
        header_results = [checks.Result(i, UNKNOWN, "headers_unknown") for i in checks.HEADER_CHECKS]
    else:
        header_results = [
            checks.check_hsts(headers, is_https),
            checks.check_csp(headers),
            checks.check_frame(headers),
            checks.check_mime(headers),
            checks.check_referrer(headers),
            checks.check_permissions(headers),
            checks.check_cookies(headers),
        ]
    results = (
        checks.check_https(is_https, http_redirects),
        checks.check_tls(is_https, page.cert_expires, page.cert_error, now),
        *header_results,
        checks.check_spf(domain, spf_records),
        checks.check_dmarc(domain, dmarc_records),
    )
    return Report(page.target.url, results, now, domain)


def scan(raw_url):
    """Scan a website. Raises network.ScanError with a reason for the visitor."""
    target = network.parse_url(raw_url)
    with ThreadPoolExecutor(max_workers=3) as pool:
        redirects = pool.submit(network.http_redirects_to_https, target.host)
        page = network.fetch_site(target)
        domain = checks.email_domain(page.target.host)
        spf = pool.submit(network.txt_records, domain) if domain else None
        dmarc = pool.submit(network.txt_records, f"_dmarc.{domain}") if domain else None
        return build_report(
            page, redirects.result(), domain,
            spf.result() if spf else None, dmarc.result() if dmarc else None,
        )
