"""Safe outbound requests: public hosts only, standard web ports only.

The IP address that passes the public-address check is the one we connect to,
so a hostname cannot switch to a private address between check and use.
"""

import http.client
import ipaddress
import json
import socket
import ssl
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from email.message import Message

USER_AGENT = "WebsiteHealthCheck/1.0"
# Time limits in seconds. The slowest scan is HTTPS, then the HTTP fallback, then
# both DNS providers: 14 + 5 + 2 * 3 = 25, inside the 30 allowed in vercel.json.
HTTPS_BUDGET = 14
HTTP_FALLBACK_BUDGET = 5
DNS_TIMEOUT = 3
CONNECT_TIMEOUT = 5
CONNECT_ROUNDS = 2
MAX_REDIRECTS = 5
MAX_ADDRESSES = 3
MAX_URL_LENGTH = 2048
REDIRECT_CODES = {301, 302, 303, 307, 308}
DEFAULT_PORTS = {"http": 80, "https": 443}
DNS_PROVIDERS = ("https://cloudflare-dns.com/dns-query", "https://dns.google/resolve")

# IPv6 ranges that can carry an embedded (possibly private) IPv4 address.
TUNNEL_NETWORKS = tuple(
    ipaddress.ip_network(net) for net in ("64:ff9b::/96", "2002::/16", "2001::/32")
)

# OpenSSL verify codes that prove the certificate itself is bad. Other codes,
# such as 20 (missing issuer), can also be caused by the machine we run on.
CERT_ERRORS = {10: "expired", 18: "self_signed", 19: "self_signed", 62: "wrong_host"}


class ScanError(Exception):
    """A problem to explain to the visitor. `key` is a TEXT key."""

    key = "error_unreachable"


class InvalidURL(ScanError):
    key = "error_invalid"


class HostNotFound(ScanError):
    key = "error_dns"


class BlockedHost(ScanError):
    key = "error_private"


class Unreachable(ScanError):
    key = "error_unreachable"


@dataclass(frozen=True)
class Target:
    scheme: str
    host: str
    path: str = "/"

    @property
    def url(self):
        return f"{self.scheme}://{self.host}{self.path}"


@dataclass(frozen=True)
class Page:
    target: Target
    headers: Message | None  # None: bad certificate, and then no answer in time
    cert_expires: datetime | None = None
    cert_error: str | None = None  # expired, self_signed, wrong_host, unverified


def parse_url(raw):
    """Turn visitor input or a redirect location into a safe Target."""
    raw = raw.strip()
    if not raw or len(raw) > MAX_URL_LENGTH:
        raise InvalidURL("empty or too long")
    if "://" not in raw:
        raw = "https://" + raw
    try:
        parts = urllib.parse.urlsplit(raw)
        scheme, port = parts.scheme.lower(), parts.port
        host = (parts.hostname or "").rstrip(".").encode("idna").decode("ascii")
    except ValueError as error:  # includes UnicodeError
        raise InvalidURL(str(error)) from error
    if scheme not in DEFAULT_PORTS or port not in (None, DEFAULT_PORTS.get(scheme)):
        raise InvalidURL("unsupported scheme or port")
    if parts.username is not None or not host or ":" in host or any(c.isspace() for c in host):
        raise InvalidURL("unsupported host")
    path = urllib.parse.quote(parts.path or "/", safe="/%:@!$&'()*+,;=~")
    if parts.query:
        path += "?" + urllib.parse.quote(parts.query, safe="/?%:@!$&'()*+,;=~[]")
    return Target(scheme, host, path)


def is_public_ip(address):
    ip = ipaddress.ip_address(address)
    ip = getattr(ip, "ipv4_mapped", None) or ip
    if any(ip in network for network in TUNNEL_NETWORKS if network.version == ip.version):
        return False
    return ip.is_global and not ip.is_multicast


def resolve_public(host):
    """Return the host's addresses, or raise if any of them is not public."""
    try:
        infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError) as error:  # some hosts raise plain OSError here
        raise HostNotFound(host) from error
    addresses = list(dict.fromkeys(info[4][0] for info in infos))
    if not addresses:
        raise HostNotFound(host)
    if not all(is_public_ip(address) for address in addresses):
        raise BlockedHost(host)
    return sorted(addresses, key=lambda address: ":" in address)  # IPv4 first


def time_left(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("out of time")
    return remaining


def open_socket(host, port, deadline):
    """Connect to a checked address. Tries each one again if packets were lost."""
    last_error = None
    for address in resolve_public(host)[:MAX_ADDRESSES] * CONNECT_ROUNDS:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        try:
            return socket.create_connection((address, port), min(CONNECT_TIMEOUT, remaining))
        except OSError as error:
            last_error = error
    raise Unreachable(host) from last_error


def _request_once(target, deadline, verify):
    """Send one GET without following redirects. Returns status, headers, expiry."""
    port = DEFAULT_PORTS[target.scheme]
    connection = http.client.HTTPConnection(target.host, port)
    sock = open_socket(target.host, port, deadline)
    expires = None
    try:
        if target.scheme == "https":
            context = ssl.create_default_context()
            if not verify:
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
            sock.settimeout(time_left(deadline))
            sock = context.wrap_socket(sock, server_hostname=target.host)
            not_after = sock.getpeercert().get("notAfter")
            if not_after:
                expires = datetime.fromtimestamp(ssl.cert_time_to_seconds(not_after), timezone.utc)
        sock.settimeout(time_left(deadline))
        connection.sock = sock
        connection.request("GET", target.path, headers={
            "User-Agent": USER_AGENT, "Accept": "text/html,*/*;q=0.8", "Connection": "close",
        })
        response = connection.getresponse()
        return response.status, response.headers, expires
    finally:
        connection.close()
        sock.close()


def _request(target, deadline):
    """Request a page. A bad certificate is reported, not treated as a dead site."""
    try:
        try:
            return *_request_once(target, deadline, verify=True), None
        except ssl.SSLCertVerificationError as error:
            reason = CERT_ERRORS.get(error.verify_code, "unverified")
            try:
                return *_request_once(target, deadline, verify=False), reason
            except (OSError, http.client.HTTPException, ScanError):
                if reason == "unverified":
                    raise
                return None, None, None, reason  # still worth reporting
    except (OSError, http.client.HTTPException) as error:
        raise Unreachable(target.host) from error


def _redirect_target(current, location):
    try:  # http.client decodes headers as latin-1; many servers send UTF-8.
        location = location.encode("latin-1").decode("utf-8")
    except UnicodeError:
        pass
    try:
        return parse_url(urllib.parse.urljoin(current.url, location))
    except (ScanError, ValueError) as error:
        raise Unreachable("unsupported redirect") from error


def fetch(target, stop_at_https=False, budget=HTTPS_BUDGET):
    """Follow redirects, checking every hop, and return the final Page."""
    deadline = time.monotonic() + budget
    cert_error = None
    for _ in range(MAX_REDIRECTS + 1):
        status, headers, expires, hop_error = _request(target, deadline)
        cert_error = cert_error or hop_error
        if headers is None:
            return Page(target, None, None, cert_error)
        location = headers.get("Location")
        if status not in REDIRECT_CODES or not location:
            return Page(target, headers, expires, cert_error)
        target = _redirect_target(target, location)
        if stop_at_https and target.scheme == "https":
            return Page(target, headers)
    raise Unreachable("too many redirects")


def fetch_site(target):
    """Prefer HTTPS whatever was typed; fall back to HTTP if HTTPS is not served."""
    try:
        return fetch(replace(target, scheme="https"))
    except Unreachable as https_error:
        try:
            return fetch(replace(target, scheme="http"), budget=HTTP_FALLBACK_BUDGET)
        except ScanError:
            raise https_error from None


def http_redirects_to_https(host):
    """True or False, or None when plain HTTP does not answer at all."""
    try:
        page = fetch(Target("http", host), stop_at_https=True)
    except ScanError:
        return None
    return page.target.scheme == "https"


def txt_records(name):
    """Return the TXT records for a name, or None when DNS cannot be checked."""
    query = urllib.parse.urlencode({"name": name, "type": "TXT"})
    for provider in DNS_PROVIDERS:
        request = urllib.request.Request(
            f"{provider}?{query}",
            headers={"Accept": "application/dns-json", "User-Agent": USER_AGENT},
        )
        try:
            with urllib.request.urlopen(request, timeout=DNS_TIMEOUT) as response:
                data = json.load(response)
        except (OSError, ValueError, http.client.HTTPException):
            continue
        if data.get("Status") not in (0, 3):  # NOERROR, NXDOMAIN
            continue
        return [
            answer.get("data", "").replace('" "', "").strip('"')
            for answer in data.get("Answer", []) if answer.get("type") == 16
        ]
    return None
