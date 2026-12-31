"""Pure check logic: takes headers and records, returns results. No network."""

import re
from dataclasses import dataclass, field

PASS, WARN, FAIL, UNKNOWN = "pass", "warn", "fail", "unknown"

HSTS_MIN_SECONDS = 180 * 24 * 60 * 60
TLS_WARN_DAYS = 14

SAFE_REFERRER_POLICIES = {
    "no-referrer", "same-origin", "strict-origin",
    "strict-origin-when-cross-origin", "origin-when-cross-origin",
}
REFERRER_POLICIES = SAFE_REFERRER_POLICIES | {
    "origin", "unsafe-url", "no-referrer-when-downgrade",
}
PRIVATE_FEATURES = ("camera", "microphone", "geolocation")

# Second-level labels used under country domains, such as example.co.jp.
SECOND_LEVEL = {
    "ac", "ad", "co", "com", "ed", "edu", "go", "gov", "gr", "lg", "ne", "net", "or", "org",
}
# Hosting domains shared by many customers: their email records are not the visitor's.
SHARED_HOSTS = {
    "azurewebsites.net", "blogspot.com", "cloudfront.net", "firebaseapp.com", "fly.dev",
    "github.io", "gitlab.io", "herokuapp.com", "jimdofree.com", "myshopify.com",
    "netlify.app", "onrender.com", "pages.dev", "vercel.app", "web.app", "wixsite.com",
    "wordpress.com", "workers.dev",
}


@dataclass(frozen=True)
class Check:
    id: str
    group: str
    points: int
    owner: str


CHECKS = {check.id: check for check in (
    Check("https", "connection", 15, "owner_dev"),
    Check("tls", "connection", 10, "owner_dev"),
    Check("hsts", "connection", 10, "owner_dev"),
    Check("csp", "browser", 15, "owner_dev"),
    Check("frame", "browser", 8, "owner_dev"),
    Check("mime", "browser", 7, "owner_dev"),
    Check("referrer", "browser", 7, "owner_dev"),
    Check("permissions", "browser", 3, "owner_dev"),
    Check("cookies", "browser", 5, "owner_dev"),
    Check("spf", "email", 10, "owner_email"),
    Check("dmarc", "email", 10, "owner_email"),
)}
HEADER_CHECKS = ("hsts", "csp", "frame", "mime", "referrer", "permissions", "cookies")
GROUPS = ("connection", "browser", "email")


@dataclass(frozen=True)
class Result:
    id: str
    status: str
    detail: str  # key in i18n.DETAILS
    args: dict = field(default_factory=dict)
    partial: int = 0  # points given for a warning

    @property
    def check(self):
        return CHECKS[self.id]

    @property
    def earned(self):
        return {PASS: self.check.points, WARN: self.partial}.get(self.status, 0)

    @property
    def lost(self):
        return 0 if self.status == UNKNOWN else self.check.points - self.earned


def check_https(is_https, http_redirects):
    if not is_https:
        return Result("https", FAIL, "https_missing")
    if http_redirects is False:
        return Result("https", WARN, "https_no_redirect", partial=8)
    return Result("https", PASS, "https_ok")


def check_tls(is_https, expires, cert_error, now):
    if cert_error == "unverified":
        return Result("tls", UNKNOWN, "tls_unverified")
    if cert_error:
        return Result("tls", FAIL, f"tls_{cert_error}")
    if not is_https:
        return Result("tls", FAIL, "tls_missing")
    if expires is None:
        return Result("tls", UNKNOWN, "tls_unverified")
    days = (expires - now).days
    if days <= TLS_WARN_DAYS:
        return Result("tls", WARN, "tls_days", {"days": days}, partial=5)
    return Result("tls", PASS, "tls_days", {"days": days})


def check_hsts(headers, is_https):
    match = re.search(r'max-age\s*=\s*"?(\d+)', headers.get("Strict-Transport-Security") or "", re.I)
    seconds = int(match.group(1)) if match else 0
    if not seconds or not is_https:  # browsers ignore HSTS over plain HTTP
        return Result("hsts", FAIL, "header_missing")
    if seconds < HSTS_MIN_SECONDS:
        return Result("hsts", WARN, "hsts_short", {"days": seconds // 86400}, partial=5)
    return Result("hsts", PASS, "header_found")


def parse_csp(headers):
    """Return one {directive: [sources]} dict per policy the browser enforces."""
    policies = []
    for value in headers.get_all("Content-Security-Policy") or []:
        for policy in value.lower().split(","):
            directives = {}
            for part in policy.split(";"):
                words = part.split()
                if words:
                    directives.setdefault(words[0], words[1:])
            if directives:
                policies.append(directives)
    return policies


def script_sources_are_strict(policy):
    sources = policy.get("script-src", policy.get("default-src"))
    if sources is None or "'unsafe-eval'" in sources:
        return False
    has_nonce = any(s.startswith(("'nonce-", "'sha256-", "'sha384-", "'sha512-")) for s in sources)
    # Browsers ignore 'unsafe-inline' when a nonce or hash is present, and
    # ignore host lists when 'strict-dynamic' is present.
    if "'unsafe-inline'" in sources and not has_nonce:
        return False
    if "'strict-dynamic'" in sources and has_nonce:
        return True
    return not {"*", "http:", "https:", "data:"} & set(sources)


def check_csp(headers):
    policies = parse_csp(headers)
    if any(script_sources_are_strict(policy) for policy in policies):
        return Result("csp", PASS, "csp_ok")
    if policies:
        return Result("csp", WARN, "csp_weak", partial=5)
    if headers.get("Content-Security-Policy-Report-Only"):
        return Result("csp", FAIL, "csp_report_only")
    return Result("csp", FAIL, "header_missing")


def check_frame(headers):
    ancestors = [p["frame-ancestors"] for p in parse_csp(headers) if "frame-ancestors" in p]
    if ancestors:  # browsers then ignore X-Frame-Options
        protected = any(not {"*", "http:", "https:"} & set(sources) for sources in ancestors)
    else:
        protected = (headers.get("X-Frame-Options") or "").strip().upper() in ("DENY", "SAMEORIGIN")
    return Result("frame", PASS, "header_found") if protected else Result("frame", FAIL, "header_missing")


def check_mime(headers):
    ok = (headers.get("X-Content-Type-Options") or "").strip().lower() == "nosniff"
    return Result("mime", PASS, "header_found") if ok else Result("mime", FAIL, "header_missing")


def check_referrer(headers):
    value = ",".join(headers.get_all("Referrer-Policy") or [])
    known = [p for p in (part.strip().lower() for part in value.split(",")) if p in REFERRER_POLICIES]
    if not known:
        return Result("referrer", FAIL, "header_missing")
    policy = known[-1]  # browsers use the last value they understand
    status = PASS if policy in SAFE_REFERRER_POLICIES else FAIL
    return Result("referrer", status, "value", {"value": policy})


def check_permissions(headers):
    value = ",".join(headers.get_all("Permissions-Policy") or []).lower().replace(" ", "")
    if not value:
        return Result("permissions", FAIL, "header_missing")
    rules = dict(re.findall(r"([a-z-]+)=(\([^)]*\)|[^,]*)", value))
    if all(feature in rules and "*" not in rules[feature] for feature in PRIVATE_FEATURES):
        return Result("permissions", PASS, "header_found")
    return Result("permissions", WARN, "permissions_partial", partial=1)


def check_cookies(headers):
    cookies = headers.get_all("Set-Cookie") or []
    if not cookies:
        return Result("cookies", PASS, "cookies_none")
    flags = [{part.strip().lower().split("=")[0] for part in c.split(";")[1:]} for c in cookies]
    if all({"secure", "httponly", "samesite"} <= f for f in flags):
        return Result("cookies", PASS, "cookies_ok")
    if all("secure" in f for f in flags):
        return Result("cookies", WARN, "cookies_partial", partial=2)
    return Result("cookies", FAIL, "cookies_insecure")


def email_domain(host):
    """Return the main domain email is sent from, or None on shared hosting."""
    labels = host.lower().split(".")
    if len(labels) < 2 or labels[-1].isdigit():
        return None
    if any(host == shared or host.endswith("." + shared) for shared in SHARED_HOSTS):
        return None
    country_style = len(labels) > 2 and len(labels[-1]) == 2 and labels[-2] in SECOND_LEVEL
    return ".".join(labels[-3 if country_style else -2:])


def check_spf(domain, records):
    if domain is None:
        return Result("spf", UNKNOWN, "email_shared")
    if records is None:
        return Result("spf", UNKNOWN, "dns_unknown")
    found = [r.lower().split() for r in records if r.lower().split(" ")[0] == "v=spf1"]
    args = {"domain": domain}
    if not found:
        return Result("spf", FAIL, "record_missing", args)
    if len(found) > 1:
        return Result("spf", FAIL, "record_multiple", args)
    terms = found[0]
    if "+all" in terms or "all" in terms:
        return Result("spf", FAIL, "spf_open", args)
    if {"-all", "~all"} & set(terms) or any(t.startswith("redirect=") for t in terms):
        return Result("spf", PASS, "record_found", args)
    return Result("spf", WARN, "spf_neutral", args, partial=5)


def check_dmarc(domain, records):
    if domain is None:
        return Result("dmarc", UNKNOWN, "email_shared")
    if records is None:
        return Result("dmarc", UNKNOWN, "dns_unknown")
    found = [r for r in records if r.lower().replace(" ", "").startswith("v=dmarc1")]
    if not found:
        return Result("dmarc", FAIL, "record_missing", {"domain": domain})
    if len(found) > 1:
        return Result("dmarc", FAIL, "record_multiple", {"domain": domain})
    tags = {}
    for part in found[0].split(";"):
        name, _, value = part.partition("=")
        tags[name.strip().lower()] = value.strip().lower()
    policy, percent = tags.get("p"), tags.get("pct", "100")
    if not re.fullmatch(r"[0-9]{1,3}", percent):
        percent = "100"  # receivers ignore a value they cannot read
    if policy not in ("none", "quarantine", "reject"):
        return Result("dmarc", FAIL, "dmarc_invalid", {"domain": domain})
    value = f"p={policy}" + ("" if percent == "100" else f", pct={percent}")
    args = {"domain": domain, "value": value}
    if policy == "none" or percent != "100":
        return Result("dmarc", WARN, "dmarc_value", args, partial=5)
    return Result("dmarc", PASS, "dmarc_value", args)
