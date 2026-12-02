"""
Enterprise security utilities: SSRF guard, rate limiting, validation, safe fetch.
Stdlib only. Thread-safe.
"""
import http.client
import ipaddress
import re
import socket
import ssl
import time
import urllib.parse
from typing import Dict, Tuple

_BLOCKED_HOSTNAMES = {
    "localhost", "metadata.google.internal",
}
_PRIVATE_NETS = [
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("fe80::/10"),
    ipaddress.ip_network("fc00::/7"),
]
_HOST_DENY_RE = re.compile(
    r"(localhost|\.local$|\.internal$|\.lan$|169\.254\.|metadata\.google)",
    re.IGNORECASE,
)


def _ip_blocked(ip: "ipaddress._BaseAddress") -> bool:
    """True if IP is private/link-local/loopback incl. IPv4-mapped IPv6 + 6to4/Teredo."""
    try:
        for net in _PRIVATE_NETS:
            try:
                if ip in net:
                    return True
            except TypeError:
                continue  # v4 vs v6 mismatch
        # IPv4-mapped IPv6 (::ffff:127.0.0.1) — unwrap and re-check v4 nets
        mapped = getattr(ip, "ipv4_mapped", None)
        if mapped is not None:
            for net in _PRIVATE_NETS:
                try:
                    if mapped in net:
                        return True
                except TypeError:
                    continue
        # 6to4 (2002:V4V4::/48 embeds a v4) + Teredo (2001::/32): unwrap embedded v4
        try:
            if ip.version == 6:
                packed = ip.packed
                embedded = None
                if packed[:2] == b"\x20\x02":  # 6to4
                    embedded = ipaddress.ip_address(int.from_bytes(packed[2:6], "big"))
                elif packed[:4] == b"\x20\x01\x00\x00":  # Teredo: obfuscated client v4 at tail
                    obf = int.from_bytes(packed[-4:], "big") ^ 0xFFFFFFFF
                    embedded = ipaddress.ip_address(obf)
                if embedded is not None:
                    for net in _PRIVATE_NETS:
                        try:
                            if embedded in net:
                                return True
                        except TypeError:
                            continue
        except Exception:
            pass
        # stdlib truth as backstop (catches unusual ranges)
        try:
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                # is_private covers RFC1918; keep explicit nets authoritative above
                return True
        except Exception:
            pass
    except Exception:
        return True  # fail closed on parse anomalies
    return False

MAX_FETCH_BYTES = 2_000_000
MAX_REDIRECTS = 3


def is_url_allowed(url: str) -> Tuple[bool, str]:
    """Validate a user-supplied URL against SSRF rules. Returns (allowed, reason)."""
    if not url or not isinstance(url, str):
        return False, "empty URL"
    url = url.strip()
    if len(url) > 2048:
        return False, "URL too long (max 2048 chars)"
    try:
        p = urllib.parse.urlparse(url)
    except Exception:
        return False, "unparseable URL"
    if p.scheme not in ("http", "https"):
        return False, "only http/https allowed"
    if not p.hostname:
        return False, "missing hostname"
    if "@" in (p.netloc or "") and p.hostname not in (p.netloc or ""):
        # userinfo smuggling attempt (user@host)
        if "@" in url.split("://", 1)[-1].split("/", 1)[0]:
            # allow legit userinfo? No — deny for SSRF safety
            return False, "userinfo in URL not allowed"
    host = p.hostname.lower().rstrip(".")
    if host in _BLOCKED_HOSTNAMES or _HOST_DENY_RE.search(host):
        return False, f"blocked host: {host}"
    # Fast literal-IP check (no DNS)
    try:
        ip = ipaddress.ip_address(host)
        if _ip_blocked(ip):
            return False, f"private/link-local IP blocked: {host}"
        return True, "ok"
    except ValueError:
        pass  # hostname, resolve below
    # DNS resolve + check each A record (short timeout guarded by caller)
    try:
        old_timeout = socket.getdefaulttimeout()
        socket.setdefaulttimeout(4)
        try:
            infos = socket.getaddrinfo(host, None)
        finally:
            socket.setdefaulttimeout(old_timeout)
        for fam, _, _, _, sockaddr in infos:
            ip_str = sockaddr[0]
            try:
                ip = ipaddress.ip_address(ip_str)
            except ValueError:
                continue
            if _ip_blocked(ip):
                return False, f"host resolves to private IP: {ip_str}"
        return True, "ok"
    except Exception as e:
        return False, f"DNS resolution failed: {e}"


class _PinnedHTTPS(http.client.HTTPSConnection):
    """HTTPS connection to a pinned IP while keeping TLS SNI on the original host."""

    def __init__(self, ip, port, sni, timeout, context):
        super().__init__(ip, port, timeout=timeout, context=context)
        self._sni = sni

    def connect(self):
        self.sock = socket.create_connection(
            (self.host, self.port), self.timeout, self.source_address)
        if self._tunnel_host:
            self._tunnel()
            self.sock = self._context.wrap_socket(
                self.sock, server_hostname=self._tunnel_host)
        else:
            self.sock = self._context.wrap_socket(self.sock, server_hostname=self._sni)


def _pinned_ip(host: str, port: int):
    """Resolve once and return the first address that passes the same SSRF check."""
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except Exception:
        return None
    for _, _, _, _, sockaddr in infos:
        ip = sockaddr[0]
        probe = f"http://[{ip}]/" if ":" in ip else f"http://{ip}/"
        ok, _ = is_url_allowed(probe)
        if ok:
            return ip
    return None


def safe_fetch(url: str, timeout: int = 15, max_bytes: int = MAX_FETCH_BYTES,
               extra_headers: Dict = None) -> Dict:
    """SSRF-guarded fetch: every hop is re-validated and the checked IP is pinned."""
    def _blocked(reason, status=None, final=None, headers=None):
        return {"ok": False, "url": url, "html": "", "status": status,
                "final_url": final, "headers": headers or {}, "error": reason}

    allowed, reason = is_url_allowed(url)
    if not allowed:
        return _blocked(f"SSRF blocked: {reason}")

    hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ContentIntelligence/3.0",
            "Accept": "text/html,application/xhtml+xml,*/*"}
    if extra_headers:
        hdrs.update(extra_headers)

    current = url
    headers_out: Dict = {}
    status = None
    conn = None
    for _ in range(MAX_REDIRECTS + 1):
        allowed, reason = is_url_allowed(current)
        if not allowed:
            return _blocked(f"SSRF blocked on redirect: {reason}", status, current, headers_out)
        parsed = urllib.parse.urlparse(current)
        scheme = parsed.scheme
        host = parsed.hostname
        port = parsed.port or (443 if scheme == "https" else 80)
        ip = _pinned_ip(host, port)
        if not ip:
            return _blocked("SSRF blocked: no public IP for host", status, current, headers_out)
        path = urllib.parse.urlunparse(("", "", parsed.path or "/", parsed.params,
                                        parsed.query, ""))
        request_headers = dict(hdrs)
        default_port = (scheme == "https" and port == 443) or (scheme == "http" and port == 80)
        request_headers["Host"] = host if default_port else f"{host}:{port}"
        try:
            if scheme == "https":
                conn = _PinnedHTTPS(ip, port, host, timeout, ssl.create_default_context())
            else:
                conn = http.client.HTTPConnection(ip, port, timeout=timeout)
            conn.request("GET", path, headers=request_headers)
            resp = conn.getresponse()
            status = int(getattr(resp, "status", 0) or 0)
            headers_out = dict(resp.getheaders())
            location = resp.getheader("Location", "")
            if status in (301, 302, 303, 307, 308):
                conn.close()
                conn = None
                if not location:
                    return _blocked("redirect without Location", status, current, headers_out)
                current = urllib.parse.urljoin(current, location)
                continue
            raw = resp.read(max_bytes + 1)
            conn.close()
            conn = None
            html = raw[:max_bytes].decode("utf-8", errors="ignore")
            return {"ok": True, "url": url, "html": html, "status": status,
                    "final_url": current, "headers": headers_out, "error": None}
        except Exception as e:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass
            return _blocked(str(e)[:300], status, current, headers_out)
    return _blocked("too many redirects (max 3)", status, current, headers_out)


# ---- Rate limiting (SQLite-backed so every gunicorn worker shares counters) ----
_RATE_SCHEMA = """
CREATE TABLE IF NOT EXISTS rate_limits(
  key TEXT PRIMARY KEY, start REAL NOT NULL, count INTEGER NOT NULL);
"""


def _rate_con():
    try:
        from .persistence import _con
    except ImportError:
        from persistence import _con
    con = _con()
    con.executescript(_RATE_SCHEMA)
    return con


def check_rate_limit(ip: str, endpoint: str, limit: int, window_s: int) -> Tuple[bool, str]:
    """Return (allowed, message). Multi-process safe fixed-window counter."""
    key = f"{str(ip)[:64]}:{str(endpoint)[:64]}"
    con = _rate_con()
    try:
        con.execute("BEGIN IMMEDIATE")
        row = con.execute(
            "SELECT start, count FROM rate_limits WHERE key=?", (key,)).fetchone()
        now = time.time()
        if not row or now - float(row[0]) > window_s:
            con.execute("REPLACE INTO rate_limits(key,start,count) VALUES(?,?,?)",
                        (key, now, 1))
            con.commit()
            return True, "ok"
        if int(row[1]) >= limit:
            retry = max(1, int(window_s - (now - float(row[0]))))
            con.commit()
            return False, f"Rate limit exceeded ({limit}/{window_s}s). Retry in {retry}s."
        con.execute("UPDATE rate_limits SET count=count+1 WHERE key=?", (key,))
        con.commit()
        return True, "ok"
    except Exception:
        try:
            con.rollback()
        except Exception:
            pass
        return False, "Rate limiter unavailable; retry shortly"
    finally:
        con.close()


def _too_deep(value, level: int, max_depth: int, max_items: int) -> bool:
    if level > max_depth:
        return True
    if isinstance(value, dict):
        if len(value) > max_items:
            return True
        return any(_too_deep(v, level + 1, max_depth, max_items)
                   for v in value.values())
    if isinstance(value, (list, tuple)):
        if len(value) > max_items:
            return True
        return any(_too_deep(v, level + 1, max_depth, max_items) for v in value)
    return False


def validate_json_dict(data, max_keys: int = 200, max_depth: int = 12,
                       max_items: int = 5000) -> Tuple[bool, str]:
    if data is None:
        return False, "No JSON data received"
    if not isinstance(data, dict):
        return False, "JSON body must be an object"
    if len(data) > max_keys:
        return False, "JSON body too large"
    if _too_deep(data, 0, max_depth, max_items):
        return False, "JSON body too deeply nested or too many items"
    return True, "ok"
